import QuickLook
import UIKit
/* 試験の台本を入れる為だけのアプリ。QLFILE（ファイルの場所）を渡して起動すると、その html を「クイックルック」で見せる（メール・LINE・「ファイル」で、受け取ったファイルを開いた時に出る物と同じ部品。rev.341） */
@main class D: UIResponder, UIApplicationDelegate, QLPreviewControllerDataSource {
  var window: UIWindow?; var file: URL?
  func application(_ a: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    let w = UIWindow(frame: UIScreen.main.bounds), r = UIViewController(); r.view.backgroundColor = .white; w.rootViewController = r; w.makeKeyAndVisible(); window = w
    if let p = ProcessInfo.processInfo.environment["QLFILE"] {
      let d = FileManager.default.temporaryDirectory.appendingPathComponent("kokoro.html"); try? FileManager.default.removeItem(at: d)
      do { try FileManager.default.copyItem(at: URL(fileURLWithPath: p), to: d); file = d } catch { print("KEKKA copy", error) }
      let q = QLPreviewController(); q.dataSource = self; q.modalPresentationStyle = .fullScreen; DispatchQueue.main.async { r.present(q, animated: false) }
    }
    return true
  }
  func numberOfPreviewItems(in c: QLPreviewController) -> Int { file == nil ? 0 : 1 }
  func previewController(_ c: QLPreviewController, previewItemAt i: Int) -> QLPreviewItem { file! as NSURL }
}
