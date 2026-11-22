// ddsdecode <in.dds> <out.png> [max side] [x2]: decodes one mip of a DDS (any
// format the GPU samples, BC7 included) to a PNG, with D3D11 and WIC. The
// mip is the largest whose sides are both at most [max side] (0: the full
// image). x2 doubles alpha, for PS2 textures, whose opaque is 128.
#include <windows.h>
#include <d3d11.h>
#include <d3dcompiler.h>
#include <wincodec.h>
#include <wrl/client.h>
#include <cstdio>
#include <cstring>
#include <vector>
#pragma comment(lib, "d3d11.lib")
#pragma comment(lib, "d3dcompiler.lib")
#pragma comment(lib, "windowscodecs.lib")
#pragma comment(lib, "ole32.lib")
using Microsoft::WRL::ComPtr;

static size_t bits_per_pixel(DXGI_FORMAT f, bool *block)
{
    *block = true;
    switch (f) {
    case DXGI_FORMAT_BC1_UNORM: case DXGI_FORMAT_BC1_UNORM_SRGB: case DXGI_FORMAT_BC4_UNORM: return 4;
    case DXGI_FORMAT_BC2_UNORM: case DXGI_FORMAT_BC3_UNORM: case DXGI_FORMAT_BC5_UNORM:
    case DXGI_FORMAT_BC7_UNORM: case DXGI_FORMAT_BC7_UNORM_SRGB: case DXGI_FORMAT_BC2_UNORM_SRGB:
    case DXGI_FORMAT_BC3_UNORM_SRGB: return 8;
    default: *block = false; return 32;
    }
}

int main(int argc, char **argv)
{
    if (argc < 3) { std::fprintf(stderr, "usage: ddsdecode in.dds out.png [max side]\n"); return 2; }
    unsigned maxside = argc > 3 ? (unsigned)atoi(argv[3]) : 0;
    FILE *f = std::fopen(argv[1], "rb");
    if (!f) return 3;
    std::vector<unsigned char> d;
    unsigned char buf[65536]; size_t n;
    while ((n = std::fread(buf, 1, sizeof buf, f)) > 0) d.insert(d.end(), buf, buf + n);
    std::fclose(f);
    if (d.size() < 128 || std::memcmp(d.data(), "DDS ", 4)) return 4;
    unsigned h = *(unsigned *)&d[12], w = *(unsigned *)&d[16], mips = *(unsigned *)&d[28];
    if (!mips) mips = 1;
    size_t off = 128;
    DXGI_FORMAT fmt;
    if (!std::memcmp(&d[84], "DX10", 4)) { fmt = (DXGI_FORMAT)*(unsigned *)&d[128]; off = 148; }
    else if (!std::memcmp(&d[84], "DXT1", 4)) fmt = DXGI_FORMAT_BC1_UNORM;
    else if (!std::memcmp(&d[84], "DXT3", 4)) fmt = DXGI_FORMAT_BC2_UNORM;
    else if (!std::memcmp(&d[84], "DXT5", 4)) fmt = DXGI_FORMAT_BC3_UNORM;
    else fmt = DXGI_FORMAT_B8G8R8A8_UNORM;
    bool block;
    size_t bpp = bits_per_pixel(fmt, &block);
    unsigned level = 0, lw = w, lh = h;
    while (maxside && (lw > maxside || lh > maxside) && level + 1 < mips) {
        size_t bytes = block ? (size_t)((lw + 3) / 4) * ((lh + 3) / 4) * bpp * 2 : (size_t)lw * lh * 4;
        off += bytes; level++;
        lw = lw > 1 ? lw / 2 : 1; lh = lh > 1 ? lh / 2 : 1;
    }
    size_t pitch = block ? (size_t)((lw + 3) / 4) * bpp * 2 : (size_t)lw * 4;
    size_t bytes = block ? pitch * ((lh + 3) / 4) : pitch * lh;
    if (off + bytes > d.size()) return 5;

    ComPtr<ID3D11Device> dev; ComPtr<ID3D11DeviceContext> ctx;
    if (FAILED(D3D11CreateDevice(nullptr, D3D_DRIVER_TYPE_HARDWARE, nullptr, 0, nullptr, 0,
                                 D3D11_SDK_VERSION, &dev, nullptr, &ctx))) return 6;
    D3D11_TEXTURE2D_DESC td = {};
    td.Width = lw; td.Height = lh; td.MipLevels = 1; td.ArraySize = 1; td.Format = fmt;
    td.SampleDesc.Count = 1; td.BindFlags = D3D11_BIND_SHADER_RESOURCE;
    D3D11_SUBRESOURCE_DATA sd = { &d[off], (UINT)pitch, 0 };
    ComPtr<ID3D11Texture2D> tex, rt, staging;
    ComPtr<ID3D11ShaderResourceView> srv;
    if (FAILED(dev->CreateTexture2D(&td, &sd, &tex)) || FAILED(dev->CreateShaderResourceView(tex.Get(), nullptr, &srv))) return 7;
    td.Format = DXGI_FORMAT_B8G8R8A8_UNORM; td.BindFlags = D3D11_BIND_RENDER_TARGET;
    if (FAILED(dev->CreateTexture2D(&td, nullptr, &rt))) return 8;
    td.BindFlags = 0; td.Usage = D3D11_USAGE_STAGING; td.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
    if (FAILED(dev->CreateTexture2D(&td, nullptr, &staging))) return 9;
    ComPtr<ID3D11RenderTargetView> rtv;
    dev->CreateRenderTargetView(rt.Get(), nullptr, &rtv);
    const char *src =
        "Texture2D t : register(t0);\n"
        "float4 vs(uint i : SV_VertexID) : SV_Position { float2 p = float2((i << 1) & 2, i & 2); return float4(p * float2(2, -2) + float2(-1, 1), 0, 1); }\n"
        "float4 ps(float4 p : SV_Position) : SV_Target { return t.Load(int3(p.xy, 0)); }\n";
    ComPtr<ID3DBlob> vb, pb, err;
    if (FAILED(D3DCompile(src, strlen(src), nullptr, nullptr, nullptr, "vs", "vs_4_0", 0, 0, &vb, &err)) ||
        FAILED(D3DCompile(src, strlen(src), nullptr, nullptr, nullptr, "ps", "ps_4_0", 0, 0, &pb, &err))) return 10;
    ComPtr<ID3D11VertexShader> vsh; ComPtr<ID3D11PixelShader> psh;
    dev->CreateVertexShader(vb->GetBufferPointer(), vb->GetBufferSize(), nullptr, &vsh);
    dev->CreatePixelShader(pb->GetBufferPointer(), pb->GetBufferSize(), nullptr, &psh);
    D3D11_VIEWPORT vp = { 0, 0, (float)lw, (float)lh, 0, 1 };
    ctx->RSSetViewports(1, &vp);
    ctx->OMSetRenderTargets(1, rtv.GetAddressOf(), nullptr);
    ctx->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
    ctx->VSSetShader(vsh.Get(), nullptr, 0); ctx->PSSetShader(psh.Get(), nullptr, 0);
    ctx->PSSetShaderResources(0, 1, srv.GetAddressOf());
    ctx->Draw(3, 0);
    ctx->CopyResource(staging.Get(), rt.Get());
    D3D11_MAPPED_SUBRESOURCE m;
    if (FAILED(ctx->Map(staging.Get(), 0, D3D11_MAP_READ, 0, &m))) return 11;
    std::vector<unsigned char> px((size_t)lw * lh * 4);
    for (unsigned y = 0; y < lh; y++) std::memcpy(&px[(size_t)y * lw * 4], (unsigned char *)m.pData + (size_t)y * m.RowPitch, (size_t)lw * 4);
    ctx->Unmap(staging.Get(), 0);
    if (argc > 4 && !strcmp(argv[4], "x2"))
        for (size_t i = 3; i < px.size(); i += 4) px[i] = px[i] >= 128 ? 255 : (unsigned char)(px[i] * 2);

    CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    ComPtr<IWICImagingFactory> fac; ComPtr<IWICStream> st; ComPtr<IWICBitmapEncoder> enc; ComPtr<IWICBitmapFrameEncode> fr;
    wchar_t out[MAX_PATH]; MultiByteToWideChar(CP_UTF8, 0, argv[2], -1, out, MAX_PATH);
    WICPixelFormatGUID pf = GUID_WICPixelFormat32bppBGRA;
    if (FAILED(CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&fac))) ||
        FAILED(fac->CreateStream(&st)) || FAILED(st->InitializeFromFilename(out, GENERIC_WRITE)) ||
        FAILED(fac->CreateEncoder(GUID_ContainerFormatPng, nullptr, &enc)) || FAILED(enc->Initialize(st.Get(), WICBitmapEncoderNoCache)) ||
        FAILED(enc->CreateNewFrame(&fr, nullptr)) || FAILED(fr->Initialize(nullptr)) || FAILED(fr->SetSize(lw, lh)) ||
        FAILED(fr->SetPixelFormat(&pf)) || FAILED(fr->WritePixels(lh, lw * 4, (UINT)px.size(), px.data())) ||
        FAILED(fr->Commit()) || FAILED(enc->Commit())) return 12;
    std::printf("%ux%u level %u of %ux%u fmt %d\n", lw, lh, level, w, h, (int)fmt);
    return 0;
}
