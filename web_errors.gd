extends CanvasLayer
# Web builds only: shows the browser's error messages on screen, so a phone
# (which has no console to open) can screenshot them. Added to find why
# phone browsers draw Saltmere's ground black (T42). Tap the panel to hide it.

const POLL := 1.0
const MAX_LINES := 14

var label: Label
var panel: ColorRect
var shown := 0
var t := 0.0
var active := false
var dismissed := false   # tapped away: stays hidden for this run


func _ready() -> void:
	if not OS.has_feature("web"):
		return
	active = true
	layer = 100
	JavaScriptBridge.eval("""
	(function () {
		if (window.__mirErrs) return;
		window.__mirErrs = [];
		var keep = function (kind, orig) {
			return function () {
				try {
					var s = Array.prototype.map.call(arguments, function (a) {
						return (a && a.stack) ? String(a.stack) : String(a);
					}).join(' ');
					window.__mirErrs.push(kind + ': ' + s);
				} catch (e) {}
				return orig.apply(console, arguments);
			};
		};
		console.error = keep('E', console.error);
		console.warn = keep('W', console.warn);
		window.addEventListener('error', function (ev) { window.__mirErrs.push('JS: ' + ev.message); });
		try {
			var gl = document.createElement('canvas').getContext('webgl2');
			var info = 'no webgl2';
			if (gl) {
				var dbg = gl.getExtension('WEBGL_debug_renderer_info');
				info = (dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER))
					+ ' | tex units ' + gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS)
					+ ' | frag vec4 ' + gl.getParameter(gl.MAX_FRAGMENT_UNIFORM_VECTORS)
					+ ' | ubo ' + gl.getParameter(gl.MAX_UNIFORM_BLOCK_SIZE)
					+ ' | highp ' + gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT).precision;
			}
			window.__mirInfo = info;
		} catch (e) { window.__mirInfo = 'gl info failed: ' + e; }
	})();
	""", true)
	panel = ColorRect.new()
	panel.color = Color(0, 0, 0, 0.8)
	panel.position = Vector2(8, 120)
	panel.size = Vector2(1264, 10)
	panel.visible = false
	panel.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and ev.pressed:
			panel.visible = false
			dismissed = true)
	add_child(panel)
	label = Label.new()
	label.position = Vector2(8, 4)
	label.size = Vector2(1248, 10)
	label.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	label.add_theme_font_size_override("font_size", 14)
	label.add_theme_color_override("font_color", Color(1, 0.75, 0.6))
	panel.add_child(label)


func _process(delta: float) -> void:
	if not active or dismissed:
		return
	t += delta
	if t < POLL:
		return
	t = 0.0
	var n := int(JavaScriptBridge.eval("window.__mirErrs ? window.__mirErrs.length : 0", true))
	if n <= shown:
		return
	shown = n
	var text := "Browser errors (tap to hide) | %s | %s\n" % [
		RenderingServer.get_video_adapter_name(), str(JavaScriptBridge.eval("window.__mirInfo", true))]
	var lines: String = str(JavaScriptBridge.eval(
		"window.__mirErrs.slice(0, %d).map(function (s) { return s.slice(0, 400); }).join('\\n')" % MAX_LINES, true))
	text += lines
	if n > MAX_LINES:
		text += "\n… %d more" % (n - MAX_LINES)
	label.text = text
	label.size = Vector2(1248, 10)
	panel.size = Vector2(1264, label.get_minimum_size().y + 8)
	panel.visible = true
