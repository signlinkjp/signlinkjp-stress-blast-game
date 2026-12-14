import SwiftUI
import WebKit
import CoreHaptics
import UIKit

@main struct StressBlastApp: App {
    var body: some Scene { WindowGroup { GameWebView().ignoresSafeArea().background(Color.black) } }
}
final class Haptics: NSObject, WKScriptMessageHandler {
    private var engine: CHHapticEngine?
    private var player: CHHapticPatternPlayer?
    func stop() { try? player?.stop(atTime: CHHapticTimeImmediate); player = nil }
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.name == "stressBlastHaptic", let pattern = message.body as? [NSNumber], pattern.count <= 16 else { return }
        let values = pattern.map { max(0, min(1000, $0.doubleValue)) }
        guard values.reduce(0,+) <= 3000 else { return }
        stop()
        guard values.contains(where: { $0 > 0 }) else { return }
        guard CHHapticEngine.capabilitiesForHardware().supportsHaptics else {
            UIImpactFeedbackGenerator(style: .medium).impactOccurred(); return
        }
        do {
            if engine == nil { let e = try CHHapticEngine(); e.isAutoShutdownEnabled = true
                e.resetHandler = { [weak self] in self?.player = nil; try? self?.engine?.start() }
                e.stoppedHandler = { [weak self] _ in self?.player = nil }
                engine = e }
            guard let engine else { return }
            try engine.start()
            var events = [CHHapticEvent](); var time = 0.0
            for (i, ms) in values.enumerated() {
                if i % 2 == 0 && ms > 0 {
                    let intensity = Float(min(0.96, 0.22 + ms/125))
                    if ms >= 70 {
                        let transient = [CHHapticEventParameter(parameterID: .hapticIntensity, value: intensity), CHHapticEventParameter(parameterID: .hapticSharpness, value: i == 0 ? 0.9 : 0.5)]
                        events.append(CHHapticEvent(eventType: .hapticTransient, parameters: transient, relativeTime: time))
                    }
                    let params = [CHHapticEventParameter(parameterID: .hapticIntensity, value: intensity), CHHapticEventParameter(parameterID: .hapticSharpness, value: i == 0 ? 0.7 : 0.32)]
                    events.append(CHHapticEvent(eventType: .hapticContinuous, parameters: params, relativeTime: time, duration: max(0.01, ms/1000)))
                }
                time += ms/1000
            }
            let h = try CHHapticPattern(events: events, parameters: [])
            let p = try engine.makePlayer(with: h); player = p; try p.start(atTime: CHHapticTimeImmediate)
        } catch { engine = nil; UIImpactFeedbackGenerator(style: .medium).impactOccurred() }
    }
}
struct GameWebView: UIViewRepresentable {
    final class Coordinator: NSObject, WKNavigationDelegate {
        let haptics = Haptics()
        var observers = [NSObjectProtocol]()
        deinit { for o in observers { NotificationCenter.default.removeObserver(o) } }
        func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            // The app is offline: only the bundled file loads in place. The privacy
            // policy's contact link opens in Mail instead of inside the game.
            let url = action.request.url
            if url?.isFileURL == true || url?.absoluteString == "about:blank" || url?.scheme == "data" {
                decisionHandler(.allow); return
            }
            if let url, ["mailto", "tel"].contains(url.scheme ?? "") {
                UIApplication.shared.open(url, options: [:], completionHandler: nil)
            }
            decisionHandler(.cancel)
        }
    }
    func makeCoordinator() -> Coordinator { Coordinator() }
    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration(); config.allowsInlineMediaPlayback = true; config.mediaTypesRequiringUserActionForPlayback = []
        config.userContentController.add(context.coordinator.haptics, name: "stressBlastHaptic")
        let view = WKWebView(frame: .zero, configuration: config); view.navigationDelegate = context.coordinator
        view.isOpaque = false; view.backgroundColor = .black; view.scrollView.isScrollEnabled = false; view.scrollView.bounces = false
        view.scrollView.contentInsetAdjustmentBehavior = .never
        let coordinator = context.coordinator
        coordinator.observers.append(NotificationCenter.default.addObserver(forName: UIApplication.willResignActiveNotification, object: nil, queue: .main) { [weak view, weak coordinator] _ in
            coordinator?.haptics.stop(); view?.evaluateJavaScript("window.dispatchEvent(new Event('blur'))", completionHandler: nil)
        })
        if let url = Bundle.main.url(forResource: "index", withExtension: "html") { view.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent()) }
        return view
    }
    func updateUIView(_ uiView: WKWebView, context: Context) {}
    static func dismantleUIView(_ uiView: WKWebView, coordinator: Coordinator) { coordinator.haptics.stop(); uiView.configuration.userContentController.removeScriptMessageHandler(forName: "stressBlastHaptic") }
}
