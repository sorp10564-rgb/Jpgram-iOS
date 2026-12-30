import AppKit

let dir = URL(fileURLWithPath: "Telegram-Mac/Assets.xcassets/AppIcon.appiconset")
for file in try FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) where file.pathExtension == "png" {
    let n = Int(file.lastPathComponent.dropFirst(5).prefix(while: { $0.isNumber }))!
    let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    let ctx = NSGraphicsContext(bitmapImageRep: bitmap)!
    NSGraphicsContext.current = ctx
    ctx.cgContext.scaleBy(x: CGFloat(n)/1024, y: CGFloat(n)/1024)
    NSColor(calibratedRed: 0.06, green: 0.37, blue: 0.75, alpha: 1).setFill()
    NSBezierPath(roundedRect: NSRect(x: 80, y: 80, width: 864, height: 864), xRadius: 205, yRadius: 205).fill()
    let label = NSAttributedString(string: "J", attributes: [.font: NSFont.systemFont(ofSize: 680, weight: .heavy), .foregroundColor: NSColor.white])
    label.draw(at: NSPoint(x: (1024 - label.size().width)/2, y: (1024 - label.size().height)/2))
    NSGraphicsContext.current = nil
    try bitmap.representation(using: .png, properties: [:])!.write(to: file)
}
