import Foundation
import CoreImage
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
import Vision

let canonical = "https://franz-josefposs.de/visitenkarte/"
let destination = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "assets/vcard-qr.png"
let filter = CIFilter(name: "CIQRCodeGenerator")!
filter.setValue(Data(canonical.utf8), forKey: "inputMessage")
filter.setValue("M", forKey: "inputCorrectionLevel")
let raw = filter.outputImage!
let modules = Int(raw.extent.width)
let scale = 10
let border = 4 * scale
let side = modules * scale + 2 * border
let ci = CIContext(options: [.useSoftwareRenderer: true])
let image = ci.createCGImage(raw.transformed(by: CGAffineTransform(scaleX: CGFloat(scale), y: CGFloat(scale))), from: CGRect(x: 0, y: 0, width: modules*scale, height: modules*scale))!
let ctx = CGContext(data: nil, width: side, height: side, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
ctx.setFillColor(gray: 1, alpha: 1)
ctx.fill(CGRect(x: 0, y: 0, width: side, height: side))
ctx.interpolationQuality = .none
ctx.draw(image, in: CGRect(x: border, y: border, width: modules*scale, height: modules*scale))
let finished=ctx.makeImage()!
let dest=CGImageDestinationCreateWithURL(URL(fileURLWithPath:destination) as CFURL, UTType.png.identifier as CFString, 1,nil)!
CGImageDestinationAddImage(dest, finished, nil)
precondition(CGImageDestinationFinalize(dest), "PNG write failure")
let detector=VNDetectBarcodesRequest();detector.symbologies=[.qr]
try VNImageRequestHandler(url: URL(fileURLWithPath:destination)).perform([detector])
precondition(detector.results?.count == 1 && detector.results?.first?.payloadStringValue == canonical, "QR decoding mismatch")
print("PASS: \(side)x\(side) PNG, QR payload = \(canonical), decoded independently using Vision")
