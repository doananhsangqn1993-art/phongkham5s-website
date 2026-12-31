/* Điện thoại cầm dọc nhưng trình duyệt lại dựng trang rộng như máy tính (bật "Trang web cho máy tính",
   hoặc một số ứng dụng mở link kiểu này): phóng trang lên cho vừa màn hình và dùng bố cục điện thoại.
   Tệp này chạy ngay trong <head>, sau các tệp CSS. window.TY_LE là tỷ lệ đang phóng, bình thường bằng 1. */
(function (d) {
  var e = d.documentElement, k = 1, ds = [];
  window.TY_LE = 1;
  if (!(navigator.maxTouchPoints > 0) || !window.CSS || !CSS.supports("zoom", "2") || !window.matchMedia("(pointer: coarse)").matches) return;
  function tinh() {
    var w = e.clientWidth * k, h = window.innerHeight, s = Math.min(screen.width, screen.height), nho = s >= 300 && s < 600;
    if (!(w > 600 && h > w && (nho || h / w > 1.6))) return 1;
    return w / (nho ? Math.max(360, Math.min(430, s)) : 400);
  }
  // Đổi mốc @media và đơn vị vw, vh theo tỷ lệ phóng, vì zoom không tự đổi hai thứ này
  function doi(css, goc) {
    return css.replace(/@media[^{]+/g, function (m) { return m.replace(/([\d.]+)px/g, function (_, n) { return (n * k).toFixed(2) + "px"; }); })
      .replace(/(\d*\.?\d+)([sdl]?vh|vw)\b/g, function (_, n, u) { return (n / k).toFixed(4) + u; })
      .replace(/url\("(?!data:|https?:)([^"]+)"\)/g, function (_, u) { return 'url("' + new URL(u, goc) + '")'; });
  }
  function them(o) {
    if (o.nodeName === "STYLE" && !o.hasAttribute("data-rong")) { ds.push([o, o.textContent]); o.textContent = doi(o.textContent, d.baseURI); return; }
    if (o.nodeName !== "LINK" || o.rel !== "stylesheet" || !o.sheet || o.href.indexOf(location.origin) !== 0) return;
    var t = "", s = d.createElement("style");
    try { [].forEach.call(o.sheet.cssRules, function (r) { t += r.cssText + "\n"; }); } catch (x) { return; }
    s.setAttribute("data-rong", ""); s.textContent = doi(t, o.href);
    o.after(s); o.sheet.disabled = true; ds.push([o, null, s]);
  }
  var ob = new MutationObserver(function (m) { m.forEach(function (x) { x.addedNodes.forEach(function (n) { if (n.nodeName === "STYLE") them(n); }); }); });
  function ap() {
    var n = tinh();
    if (Math.abs(n - k) < .02) return;
    ob.disconnect();
    ds.forEach(function (x) { if (x[2]) { x[2].remove(); x[0].sheet.disabled = false; } else x[0].textContent = x[1]; });
    ds = []; k = window.TY_LE = n; e.style.zoom = n === 1 ? "" : n;
    if (n === 1) return;
    [].slice.call(d.querySelectorAll('link[rel="stylesheet"],style')).forEach(them);
    ob.observe(e, { childList: true, subtree: true });
  }
  ap();
  // Xoay ngang rồi xoay lại thì tính lại; bàn phím bật lên không đổi bề rộng nên bỏ qua
  var rong = e.clientWidth * k;
  window.addEventListener("resize", function () { var w = e.clientWidth * k; if (Math.abs(w - rong) > 40) { rong = w; ap(); } });
})(document);
