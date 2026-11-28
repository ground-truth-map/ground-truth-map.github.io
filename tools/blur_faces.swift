// Prepare a photo for photos/: blur faces, keep the GPS position, drop all other metadata, resize. macOS only.
//   swift tools/blur_faces.swift IN OUT.jpg [x,y,w,h ...]
// Extra boxes (pixels of IN, from the top left) cover faces the detector missed.
import CoreImage
import Foundation
import ImageIO
import UniformTypeIdentifiers
import Vision

let args = Array(CommandLine.arguments.dropFirst())
func fail(_ message: String) -> Never { FileHandle.standardError.write((message + "\n").data(using: .utf8)!); exit(1) }
guard args.count >= 2, let source = CIImage(contentsOf: URL(fileURLWithPath: args[0]), options: [.applyOrientationProperty: true])
else { fail("usage: swift tools/blur_faces.swift IN OUT.jpg [x,y,w,h ...]") }
let size = source.extent.size

// Faces in a street photo are small, so look at the whole picture and then at overlapping, enlarged tiles.
func faces(in region: CGRect) -> [CGRect] {
    let zoom = max(1, 1600 / max(region.width, region.height))
    let tile = source.cropped(to: region)
        .transformed(by: CGAffineTransform(translationX: -region.minX, y: -region.minY))
        .transformed(by: CGAffineTransform(scaleX: zoom, y: zoom))
    let request = VNDetectFaceRectanglesRequest()
    do { try VNImageRequestHandler(ciImage: tile).perform([request]) } catch { fail("face detection failed: \(error)") }
    return (request.results ?? []).map { face in
        let b = face.boundingBox
        let r = CGRect(x: region.minX + b.minX * region.width, y: region.minY + b.minY * region.height,
                       width: b.width * region.width, height: b.height * region.height)
        return r.insetBy(dx: -r.width * 0.3, dy: -r.height * 0.3)
    }
}
var found: [CGRect] = []
for n in [1, 2, 3, 5] {
    let step = CGSize(width: size.width / Double(n + 1), height: size.height / Double(n + 1))
    let window = n == 1 ? size : CGSize(width: step.width * 2, height: step.height * 2)
    for column in 0..<(n == 1 ? 1 : n) {
        for row in 0..<(n == 1 ? 1 : n) {
            found += faces(in: CGRect(x: Double(column) * step.width, y: Double(row) * step.height,
                                      width: window.width, height: window.height))
        }
    }
}
let extra = args.dropFirst(2).map { text -> CGRect in
    let n = text.split(separator: ",").compactMap { Double($0) }
    guard n.count == 4 else { fail("bad box: \(text)") }
    return CGRect(x: n[0], y: size.height - n[1] - n[3], width: n[2], height: n[3])
}

var image = source
for box in found + extra {
    let r = box.intersection(source.extent).integral
    let blocks = source.clampedToExtent()
        .applyingFilter("CIPixellate", parameters: [kCIInputScaleKey: max(r.width, r.height) / 6,
                                                    kCIInputCenterKey: CIVector(x: r.midX, y: r.midY)])
        .cropped(to: r)
    image = blocks.composited(over: image)
}
let scale = min(1, 1600 / max(size.width, size.height))
image = image.transformed(by: CGAffineTransform(scaleX: scale, y: scale))

let out = URL(fileURLWithPath: args[1])
guard let pixels = CIContext().createCGImage(image, from: image.extent.integral),
      let file = CGImageDestinationCreateWithURL(out as CFURL, UTType.jpeg.identifier as CFString, 1, nil)
else { fail("cannot write \(args[1])") }
// Position only: GPS timestamps and every camera, owner and software tag stay behind.
let original = CGImageSourceCreateWithURL(URL(fileURLWithPath: args[0]) as CFURL, nil)
    .flatMap { CGImageSourceCopyPropertiesAtIndex($0, 0, nil) as? [CFString: Any] }
let wanted = [kCGImagePropertyGPSVersion, kCGImagePropertyGPSLatitudeRef, kCGImagePropertyGPSLatitude,
              kCGImagePropertyGPSLongitudeRef, kCGImagePropertyGPSLongitude, kCGImagePropertyGPSAltitudeRef,
              kCGImagePropertyGPSAltitude, kCGImagePropertyGPSImgDirectionRef, kCGImagePropertyGPSImgDirection]
let gps = (original?[kCGImagePropertyGPSDictionary] as? [CFString: Any] ?? [:]).filter { wanted.contains($0.key) }
let hasPosition = gps[kCGImagePropertyGPSLatitude] != nil && gps[kCGImagePropertyGPSLongitude] != nil
var properties: [CFString: Any] = [kCGImageDestinationLossyCompressionQuality: 0.6]
if hasPosition { properties[kCGImagePropertyGPSDictionary] = gps }
CGImageDestinationAddImage(file, pixels, properties as CFDictionary)
guard CGImageDestinationFinalize(file) else { fail("cannot write \(args[1])") }

// Keep the Exif block only when it carries the position; remove XMP, IPTC and comments always.
var bytes = [UInt8](try! Data(contentsOf: out))
var i = 2
while i + 4 <= bytes.count, bytes[i] == 0xFF, bytes[i + 1] != 0xDA {
    let end = i + 2 + Int(bytes[i + 2]) << 8 + Int(bytes[i + 3])
    let marker = bytes[i + 1]
    let isExif = marker == 0xE1 && bytes[(i + 4)..<min(i + 8, end)].elementsEqual("Exif".utf8)
    if (marker == 0xE1 && !(isExif && hasPosition)) || marker == 0xED || marker == 0xFE {
        bytes.removeSubrange(i..<end)
    } else { i = end }
}
try! Data(bytes).write(to: out)
print(hasPosition ? "GPS position kept" : "no GPS position in the original")
for f in found { print("face at \(Int(f.minX)),\(Int(size.height - f.maxY)),\(Int(f.width)),\(Int(f.height))") }
print("\(found.count) detection(s), \(extra.count) manual box(es) -> \(args[1])")
print("Open the result and check every face before committing it.")
