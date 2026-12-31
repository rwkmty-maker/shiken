import XCTest
/* クイックルック（受け取ったファイルのプレビュー）で html を見る。FILE：html の場所。STEPS：at 秒（前の動きから待って撮る）／point 横 縦（0〜1）／tap 読み上げ名／swipe up|down／turn landscape|portrait／tree／basho 名前（その名前を含む物の場所を、押さずに書き出す）／mae（いま一番前のアプリの名前と、窓のボタン） */
final class Q: XCTestCase {
  func testQL() {
    let env = ProcessInfo.processInfo.environment, tag = env["TAG"]!, out = env["OUT"]!; continueAfterFailure = true
    let s = XCUIApplication(); s.launchEnvironment["QLFILE"] = env["FILE"]!; s.launch(); var t = Date(), n = 0
    let shot = { (m: String) in n += 1; try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: String(format: "\(out)/\(tag)_%02d_\(m).png", n))) }
    let at = { (x: Double, y: Double) in s.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    for step in env["STEPS"]!.split(separator: ";").map({ $0.trimmingCharacters(in: .whitespaces) }) {
      let w = step.split(separator: " ", maxSplits: 2).map(String.init)
      switch w[0] {
      case "at": let d = Double(w[1])! - Date().timeIntervalSince(t); if d > 0 { Thread.sleep(forTimeInterval: d) }; shot(w[1])
      case "point": at(Double(w[1])!, Double(w[2])!).tap(); t = Date()
      case "yoko":   // 読み上げ名の無い物を、同じ高さにある名前の物を目印に押す：yoko 左からの pt 目印の名前
        let q = s.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", w[2])).allElementsBoundByIndex.first { $0.frame.width > 20 && $0.frame.minY > 40 } ?? s.staticTexts[w[2]], ok = q.waitForExistence(timeout: 20); print("KEKKA", tag, step, ok ? "\(q.frame)" : "無い")
        if ok { s.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: Double(w[1])!, dy: q.frame.midY)).tap() } else { XCTFail(step) }; t = Date()
      case "swipe": let (a, b) = w[1] == "up" ? (at(0.5, 0.75), at(0.5, 0.25)) : (at(0.5, 0.35), at(0.5, 0.85)); a.press(forDuration: 0.05, thenDragTo: b); t = Date()
      case "turn": XCUIDevice.shared.orientation = w[1] == "landscape" ? .landscapeLeft : .portrait; t = Date()
      case "tap": let k = step.dropFirst(4); let q = s.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", String(k))); let ok = q.firstMatch.waitForExistence(timeout: 20)
        print("KEKKA", tag, step, ok ? "\(q.allElementsBoundByIndex.map { "\($0.elementType.rawValue):\($0.frame)" })" : "無い"); if ok { let f = q.allElementsBoundByIndex.last!.frame; s.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: f.midX, dy: f.midY)).tap() }; t = Date()
      case "basho": func aruku(_ e: XCUIElementSnapshot) { if e.label.contains(step.dropFirst(6)) { print("KEKKA", tag, "basho", e.label, String(format: "左 %.1f 上 %.1f 幅 %.1f 高さ %.1f", e.frame.minX, e.frame.minY, e.frame.width, e.frame.height)) }; e.children.forEach(aruku) }
        if let q = try? s.snapshot() { print("KEKKA", tag, "窓", "\(q.frame)"); aruku(q) }
      case "tree": var all: [String] = []; func walk(_ e: XCUIElementSnapshot) { if !e.label.isEmpty && !all.contains(where: { $0.hasSuffix(e.label) }) { all.append("\(e.elementType.rawValue)=\(e.label)") }; e.children.forEach(walk) }
        if let q = try? s.snapshot() { walk(q) }; print("KEKKA", tag, "tree", all.prefix(60).joined(separator: " | "))
      case "mae": let b = XCUIApplication(bundleIdentifier: "com.apple.springboard"), sf = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari"); print("KEKKA", tag, "Safari の状態（4＝前に出ている）", sf.state.rawValue, "窓", s.alerts.allElementsBoundByIndex.map { $0.label }, b.alerts.allElementsBoundByIndex.map { $0.label }, "ボタン", s.alerts.buttons.allElementsBoundByIndex.map { $0.label })
      default: XCTFail(step)
      }
    }
    XCUIDevice.shared.orientation = .portrait
  }
}
