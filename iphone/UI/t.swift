import XCTest
/* 本物の Safari の画面を、本当にタップ・なぞりする。STEPS：「;」で区切った動きの並び（rev.334）
     tap link|button|any 読み上げ名 ／ maybe（あれば押す）／ naka（名前の物の真ん中の場所を押す。読む画面が自分で90度回して見せている時は、中の物が「押せる場所を計算できない」と出て tap が使えない）／ sheet 字|字（共有の窓の中）／ allow（許可の窓）／ app 印（ほかのアプリを前に）／ point 横 縦（0〜1 の場所をタップ）／ swipe left|right|up|down ／ pinch 倍率 ／ turn landscape|portrait ／ at 秒（前の動きからの秒で撮る）
     log（ページの中の「S 」で始まる字を書き出す）／ yomikomi 名前（その物がページに出るまで待つ。時間切れの画面なら、再読み込み）／ tree（ページの外の、窓のボタンと字の名前を書き出す）／ esc（印刷・共有の窓を閉じる） */
final class T: XCTestCase {
  func testSteps() {
    let env = ProcessInfo.processInfo.environment, tag = env["TAG"]!, out = env["OUT"]!
    let s = XCUIApplication(bundleIdentifier: "com.apple.mobilesafari"); s.activate(); continueAfterFailure = true
    var t = Date(), n = 0
    let shot = { (m: String) in n += 1; try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: String(format: "\(out)/\(tag)_%02d_\(m).png", n))) }
    let at = { (x: Double, y: Double) in s.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    for l in ["Close", "Dismiss", "close", "閉じる"] { let b = s.buttons[l].firstMatch; if b.exists && b.isHittable { b.tap(); sleep(1) } }
    for step in env["STEPS"]!.split(separator: ";").map({ $0.trimmingCharacters(in: .whitespaces) }) {
      let w = step.split(separator: " ", maxSplits: 2).map(String.init)
      switch w[0] {
      case "tap", "maybe":   // 同じ名前の物が重なっている時（読む画面・小窓の下の、元のページのボタン）は、押せる物のうち最後（一番上）を。maybe は、2秒待って無ければ何もしない
        let q = w[1] == "any" ? s.webViews.descendants(matching: .any).matching(NSPredicate(format: "label == %@", w[2])) : (w[1] == "button" ? s.webViews.buttons : s.webViews.links).matching(NSPredicate(format: "label == %@", w[2]))
        let ok = q.firstMatch.waitForExistence(timeout: w[0] == "maybe" ? 2 : 40); if !ok { print("KEKKA", tag, step, "無い"); if w[0] == "tap" { shot("nai"); XCTFail("\(tag) \(step) が無い") }; continue }
        let el = q.allElementsBoundByIndex.last { $0.exists && $0.isHittable } ?? q.firstMatch; print("KEKKA", tag, step, "\(el.frame)")
        // 画面の外の物は tap() が巻いてから押す。画面の中にあるのに「押せない」と出る時（前に開いたタブの物が重なる時）は、その場所をタップする
        if el.isHittable || !s.frame.contains(el.frame) { el.tap() } else { let f = el.frame; s.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: f.midX - s.frame.minX, dy: f.midY - s.frame.minY)).tap() }
        t = Date()
      case "naka":   // 重なっている時は最後（一番上）の、画面の中に入っている物
        let q = s.webViews.descendants(matching: .any).matching(NSPredicate(format: "label == %@", w[2])); let ok = q.firstMatch.waitForExistence(timeout: w[1] == "maybe" ? 2 : 40)
        let fs = ok ? q.allElementsBoundByIndex.filter { $0.exists }.map { $0.frame }.filter { $0.width > 1 && s.frame.contains($0) } : []; guard let f = fs.last else { print("KEKKA", tag, step, "無い"); if w[1] != "maybe" { shot("nai"); XCTFail("\(tag) \(step) が無い") }; continue }
        print("KEKKA", tag, step, "\(f)"); s.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: f.midX - s.frame.minX, dy: f.midY - s.frame.minY)).tap(); t = Date()
      case "sheet":   // 共有の窓の中の、この字を含む物を押す（「|」でどれか）
        // iOS 26 の共有の窓は、別の仕組みで出ていて、セルやボタンとして見つからない事がある。12秒待って無ければ、「@横,縦」（0〜1）の場所を押す
        let ks = step.dropFirst(6).split(separator: "|").map(String.init); var hit = false; let end = Date().addingTimeInterval(12)
        while !hit && Date() < end { for l in ks where !hit && !l.hasPrefix("@") { for q in [s.cells, s.buttons, s.staticTexts, s.otherElements] where !hit { let e = q.matching(NSPredicate(format: "label CONTAINS[c] %@", l)).firstMatch; if e.exists && s.webViews.staticTexts[e.label].exists == false { print("KEKKA", tag, "sheet", e.label, "\(e.frame)"); e.tap(); hit = true } } }; if !hit { sleep(1) } }
        if !hit { print("KEKKA", tag, step, "無い"); shot("nai"); if let p = ks.first(where: { $0.hasPrefix("@") }) { let v = p.dropFirst().split(separator: ",").map { Double($0)! }; at(v[0], v[1]).tap() } }; t = Date()
      case "allow":   // 機械が出す許可の窓
        let b = XCUIApplication(bundleIdentifier: "com.apple.springboard"); for a in [b, s] { let al = a.alerts.firstMatch; if al.waitForExistence(timeout: 3) { print("KEKKA", tag, "alert", al.label, al.buttons.allElementsBoundByIndex.map { $0.label }); al.buttons.element(boundBy: al.buttons.count - 1).tap() } }; t = Date()
      case "app": XCUIApplication(bundleIdentifier: w[1]).activate(); t = Date()
      case "point": at(Double(w[1])!, Double(w[2])!).tap(); t = Date()
      case "swipe": let (a, b) = w[1] == "left" ? (at(0.85, 0.55), at(0.15, 0.55)) : w[1] == "right" ? (at(0.15, 0.55), at(0.85, 0.55)) : w[1] == "up" ? (at(0.5, 0.75), at(0.5, 0.25)) : (at(0.5, 0.35), at(0.5, 0.8)); a.press(forDuration: 0.03, thenDragTo: b); t = Date()
      case "pinch":   // pinch 倍率 ［物の名前］。縮める時の指は、物の両端から始まる。名前が無いとページの枠の角（Safari の棒の下）から始まり、Safari のタブの一覧が開く事がある
        let pe = w.count > 2 ? s.webViews.descendants(matching: .any).matching(NSPredicate(format: "label == %@", w[2])).firstMatch : s.webViews.firstMatch; print("KEKKA", tag, step, "\(pe.frame)")
        pe.pinch(withScale: Double(w[1])!, velocity: Double(w[1])! < 1 ? -2 : 2); t = Date()
      case "turn": XCUIDevice.shared.orientation = w[1] == "landscape" ? .landscapeLeft : .portrait; t = Date()
      case "at": let d = Double(w[1])! - Date().timeIntervalSince(t); if d > 0 { Thread.sleep(forTimeInterval: d) }; shot(w[1]); print("KEKKA", tag, step, "実", Date().timeIntervalSince(t))
      case "yomikomi":   // yomikomi 名前：その名前の物がページに出るまで待つ（長くて5分）。「ページを開けません」（混んだ試験機で、初めの読み込みが60秒で時間切れ）が出ていたら、Safari の再読み込みを押す
        let q = s.webViews.descendants(matching: .any).matching(NSPredicate(format: "label == %@", w[1])).firstMatch, end = Date().addingTimeInterval(300); while !q.exists && Date() < end { let e = s.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "開けません")).firstMatch; if e.exists { let b = s.buttons.matching(NSPredicate(format: "label CONTAINS %@", "再読み込み")).firstMatch; print("KEKKA", tag, "開けません → 再読み込み", b.exists); if b.exists { b.tap() } }; sleep(5) }
        print("KEKKA", tag, step, q.exists ? "出た" : "出ない"); t = Date()
      case "log": for e in s.webViews.staticTexts.matching(NSPredicate(format: "label BEGINSWITH 'S '")).allElementsBoundByIndex where e.label.count > 9 { print("KEKKA", tag, "log", e.label) }
      case "tree":   // 1つずつ聞くと、動いている画面では途中で物が消えて止まるので、写しを1枚とって読む
        var all: [String] = []; func walk(_ e: XCUIElementSnapshot) { if [.button, .cell, .staticText, .navigationBar, .switch, .toggle, .checkBox].contains(e.elementType) && !e.label.isEmpty && !all.contains(e.label) { all.append(e.label) }; e.children.forEach(walk) }
        if let q = try? s.snapshot() { walk(q) }; print("KEKKA", tag, "tree", all.suffix(60).joined(separator: " | "))
      case "esc": for l in ["Cancel", "Close", "Done", "キャンセル", "閉じる", "close"] { let b = s.buttons[l].firstMatch; if b.exists && b.isHittable { b.tap(); print("KEKKA", tag, "esc", l); break } }; t = Date()
      default: XCTFail(step)
      }
    }
    XCUIDevice.shared.orientation = .portrait
  }
}
