import SwiftUI
import WebKit

/// Text mit Formeln (KaTeX), gleiche Darstellung wie in der Web-App. Passt seine Höhe dem Inhalt an.
struct RichText: View {
    let text: String
    var size: CGFloat = 17
    var color: String = "#f1f2f4"
    var weight: Int = 400
    @State private var height: CGFloat = 24

    var body: some View {
        RichWebView(html: Self.page(text, size: size, color: color, weight: weight), height: $height)
            .frame(height: height)
    }

    static func page(_ text: String, size: CGFloat, color: String, weight: Int) -> String {
        let json = (try? String(data: JSONEncoder().encode(text), encoding: .utf8)) ?? "\"\""
        return """
        <!doctype html><html><head><meta charset="utf-8">
        <meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
        <link rel="stylesheet" href="katex/katex.min.css">
        <script src="katex/katex.min.js"></script><script src="rich.js"></script>
        <style>
        html,body{margin:0;padding:0;background:transparent;-webkit-text-size-adjust:100%}
        body{font:\(weight) \(Int(size))px -apple-system,system-ui,sans-serif;line-height:1.45;color:\(color)}
        p{margin:0 0 .45em} p:last-child{margin-bottom:0} ul{margin:.2em 0 .5em;padding-left:1.2em}
        .gap{height:.5em} strong{color:#fff} .katex{font-size:1.08em}
        .katex-display{margin:.5em 0;overflow-x:auto;overflow-y:hidden;padding:2px 0}
        #c{display:flow-root}
        </style></head><body><div id="c"></div><script>show(\(json))</script></body></html>
        """
    }
}

struct RichWebView: UIViewRepresentable {
    let html: String
    @Binding var height: CGFloat

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> WKWebView {
        let cfg = WKWebViewConfiguration()
        cfg.userContentController.add(context.coordinator, name: "size")
        let v = WKWebView(frame: .zero, configuration: cfg)
        v.isOpaque = false
        v.backgroundColor = .clear
        v.scrollView.backgroundColor = .clear
        v.scrollView.isScrollEnabled = false
        v.scrollView.bounces = false
        v.isUserInteractionEnabled = false
        context.coordinator.load(html, into: v)
        return v
    }

    func updateUIView(_ v: WKWebView, context: Context) {
        context.coordinator.parent = self
        context.coordinator.load(html, into: v)
    }

    static func dismantleUIView(_ v: WKWebView, coordinator: Coordinator) {
        v.configuration.userContentController.removeScriptMessageHandler(forName: "size")
    }

    final class Coordinator: NSObject, WKScriptMessageHandler {
        var parent: RichWebView
        private var loaded: String?
        init(_ p: RichWebView) { parent = p }

        func load(_ html: String, into v: WKWebView) {
            guard html != loaded else { return }
            loaded = html
            v.loadHTMLString(html, baseURL: ContentStore.webURL(""))
        }

        func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) {
            if let h = m.body as? Double { update(CGFloat(h)) } else if let h = m.body as? Int { update(CGFloat(h)) }
        }

        private func update(_ h: CGFloat) {
            DispatchQueue.main.async {
                if abs(self.parent.height - h) > 0.5 { self.parent.height = max(1, h) }
            }
        }
    }
}

/// Vollbild-Webansicht für das TTD-Labor (lokale Datei mit #modus).
struct LabWebView: UIViewRepresentable {
    let file: String
    let mode: String

    func makeUIView(context: Context) -> WKWebView {
        let v = WKWebView()
        v.isOpaque = false
        v.backgroundColor = .black
        if let url = ContentStore.webURL(file), let dir = ContentStore.webURL("") {
            var comps = URLComponents(url: url, resolvingAgainstBaseURL: false)
            comps?.fragment = mode
            if let full = comps?.url { v.loadFileURL(full, allowingReadAccessTo: dir) }
        }
        return v
    }

    func updateUIView(_ v: WKWebView, context: Context) {}
}
