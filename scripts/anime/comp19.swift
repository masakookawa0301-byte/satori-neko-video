// 月夜の背景に、緑バックの猫の後ろ姿と光る煩悩魚を重ねる
// 使い方: swift comp19.swift <scenesフォルダ> <出力フォルダ>
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
func cg(_ p: String) -> CGImage { let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil)!; return CGImageSourceCreateImageAtIndex(s, 0, nil)! }
func keyed(_ img: CGImage) -> CGImage {
    let w = img.width, h = img.height
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w*4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    let p = ctx.data!.assumingMemoryBound(to: UInt8.self)
    for i in 0..<(w*h) {
        let r = Int(p[i*4]), g = Int(p[i*4+1]), b = Int(p[i*4+2])
        let spill = g - max(r, b)            // 緑の強さ
        if spill > 60 { p[i*4]=0; p[i*4+1]=0; p[i*4+2]=0; p[i*4+3]=0 }
        else if spill > 20 {                 // 縁：半透明にして緑を抜く
            let a = Double(60 - spill) / 40.0
            let ng = max(r, b)
            p[i*4] = UInt8(Double(r)*a); p[i*4+1] = UInt8(Double(ng)*a); p[i*4+2] = UInt8(Double(b)*a); p[i*4+3] = UInt8(255*a)
        } else if spill > 0 { p[i*4+1] = UInt8(max(r, b)) }
    }
    return ctx.makeImage()!
}
let a = CommandLine.arguments; let S = a[1] + "/"; let O = a[2] + "/"
let bg = cg(S+"19_moon_bg.png"), cat = keyed(cg(S+"19_cat_back.png")), glow = keyed(cg(S+"19_glow.png"))
let W = 1536, H = 1024
// 猫：下の中央、高さの半分くらい。煩悩魚：猫の上から右上の月の方へ昇る（4コマ）
let catR = CGRect(x: 768-330, y: -40, width: 660, height: 440)   // CG座標は下が0
let glowW = 1300.0, glowH = 867.0
let path: [(Double, Double, Double)] = [(560, 300, 1.0), (600, 420, 0.9), (650, 540, 0.75), (700, 660, 0.6)]
for (k, (gx, gy, s)) in path.enumerated() {
    let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W*4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .high
    ctx.draw(bg, in: CGRect(x: 0, y: 0, width: W, height: H))
    let gw = glowW*s, gh = glowH*s
    ctx.setAlpha(1.0 - Double(k)*0.12)
    ctx.draw(glow, in: CGRect(x: gx - gw/2 + 180, y: gy - gh/2 + 40, width: gw, height: gh))
    ctx.setAlpha(1.0)
    ctx.draw(cat, in: catR)
    let url = URL(fileURLWithPath: O + String(format: "%02d.png", k+1))
    let d = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(d, ctx.makeImage()!, nil); CGImageDestinationFinalize(d)
}
print("ok")
