import AppKit

let w = 1320, h = 398
let image = NSImage(size: NSSize(width: w, height: h))
func color(_ hex: UInt32) -> NSColor {
    NSColor(srgbRed: CGFloat((hex >> 16) & 255) / 255,
            green: CGFloat((hex >> 8) & 255) / 255, blue: CGFloat(hex & 255) / 255, alpha: 1)
}
func rect(_ x: CGFloat, _ top: CGFloat, _ a: CGFloat, _ b: CGFloat) -> NSRect {
    NSRect(x:x, y:CGFloat(h)-top-b, width:a, height:b)
}
func rounded(_ x: CGFloat,_ y: CGFloat,_ a: CGFloat,_ b: CGFloat,_ r: CGFloat,_ hex: UInt32) {
    color(hex).setFill(); NSBezierPath(roundedRect:rect(x,y,a,b),xRadius:r,yRadius:r).fill()
}
func text(_ value:String,_ x:CGFloat,_ y:CGFloat,_ width:CGFloat,_ size:CGFloat,
          _ hex:UInt32,_ weight:NSFont.Weight = .regular, rtl:Bool = false, mono:Bool = false) {
    let para = NSMutableParagraphStyle()
    para.alignment = rtl ? .right : .left
    para.baseWritingDirection = rtl ? .rightToLeft : .leftToRight
    let font = mono ? NSFont.monospacedSystemFont(ofSize:size,weight:weight)
                    : NSFont.systemFont(ofSize:size,weight:weight)
    NSAttributedString(string:value, attributes:[.paragraphStyle:para,.font:font,.foregroundColor:color(hex)])
        .draw(in:rect(x,y,width,size*1.65))
}
func line(_ x1:CGFloat,_ top1:CGFloat,_ x2:CGFloat,_ top2:CGFloat,_ width:CGFloat,_ hex:UInt32) {
    let p=NSBezierPath(); p.move(to:NSPoint(x:x1,y:CGFloat(h)-top1)); p.line(to:NSPoint(x:x2,y:CGFloat(h)-top2))
    p.lineWidth=width; p.lineCapStyle = .round; color(hex).setStroke(); p.stroke()
}
image.lockFocusFlipped(false)
rounded(8,8,1304,382,29,0x454161)
rounded(9,9,1302,380,28,0x1e1e30)
for column in 0..<18 {
    for row in 0..<8 { rounded(CGFloat(62+column*17),CGFloat(58+row*21),2.3,2.3,1.15,0x484262) }
}
rounded(91,58,240,151,24,0x38344e)
rounded(92,59,238,149,23,0x242439)
let p=NSBezierPath()
p.move(to:NSPoint(x:139,y:CGFloat(h)-95))
p.line(to:NSPoint(x:188,y:CGFloat(h)-133))
p.line(to:NSPoint(x:139,y:CGFloat(h)-171))
p.lineWidth=10;p.lineCapStyle = .round;p.lineJoinStyle = .round;color(0xcba6f7).setStroke();p.stroke()
line(213,171,275,171,9,0x94e2d5)

text("نو نوار",412,32,813,74,0xcdd6f4,.heavy,rtl:true)
text("کیت ویژه ترمینال برای افزایش بهره‌وری و سرعت",412,137,813,33,0xcba6f7,.semibold,rtl:true)
line(91,290,1229,290,1.5,0x52506e)
let labels=["پایه ترمینال","الزامات توسعه","بوسترها","ابزارها"]
let colors:[UInt32]=[0xcba6f7,0x89b4fa,0xf9e2af,0x94e2d5]
for i in 0..<labels.count {
    let x = CGFloat(69+(3-i)*306)
    rounded(x,267,265,80,15,0x383651)
    rounded(x+1,268,263,78,14,0x242439)
    rounded(x+10,257,52,47,12,0x1b1b2c)
    line(x+21,296,x+50,296,2,colors[i])
    text(String(format:"%02d",i+1),x+21,268,41,20,colors[i],.bold,mono:true)
    text(labels[i],x+72,298,173,23,0xcdd6f4,.semibold,rtl:true)
}
image.unlockFocus()
guard let out=image.tiffRepresentation, let rep=NSBitmapImageRep(data:out),
      let png=rep.representation(using:.png,properties:[:]) else { fatalError("PNG export failed") }
try png.write(to: URL(fileURLWithPath:CommandLine.arguments[1]), options:.atomic)
