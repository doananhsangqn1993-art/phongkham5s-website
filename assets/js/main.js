/* Các tương tác nhỏ của website. Không dùng thư viện ngoài. */
(function () {
  "use strict";
  var SITE = window.SITE || {};
  /* Nguồn khách: lưu nguồn gần nhất từ bên ngoài (UTM, quảng cáo, Google, Facebook, Zalo...) trong 30 ngày.
     Gửi kèm lịch đặt và câu hỏi về CRM; khung chat CRM cũng đọc giá trị này (pk5_nguon). */
  var nguon = (function () {
    var KEY = "pk5_nguon", found = "";
    try {
      var q = new URLSearchParams(location.search);
      if (q.get("utm_source")) found = [q.get("utm_source"), q.get("utm_medium"), q.get("utm_campaign")].filter(Boolean).join(" / ");
      else if (q.get("gclid")) found = "Quảng cáo Google";
      else if (q.get("fbclid")) found = "Quảng cáo Facebook";
      else if (document.referrer) {
        var h = new URL(document.referrer).hostname.replace(/^www\./, "");
        if (h && h !== location.hostname.replace(/^www\./, "")) found = /google\./.test(h) ? "Google" : /coccoc/.test(h) ? "Cốc Cốc" : /bing\./.test(h) ? "Bing" : /facebook|fb\.|messenger/.test(h) ? "Facebook" : /zalo/.test(h) ? "Zalo" : /tiktok/.test(h) ? "TikTok" : /youtube/.test(h) ? "YouTube" : h;
      }
      if (found) localStorage.setItem(KEY, JSON.stringify({ v: found.slice(0, 80), at: Date.now() }));
    } catch (e) {}
    return function () {
      try { var k = JSON.parse(localStorage.getItem(KEY) || "null"); if (k && k.v && Date.now() - k.at < 30 * 864e5) return k.v; } catch (e) {}
      return found || "Trực tiếp";
    };
  })();
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Menu trên điện thoại */
  var menuBtn = document.querySelector(".menu-btn");
  var menu = document.getElementById("menu");
  if (menuBtn && menu) {
    menuBtn.addEventListener("click", function () {
      var open = menuBtn.getAttribute("aria-expanded") === "true";
      menuBtn.setAttribute("aria-expanded", String(!open));
      menu.hidden = open;
    });
    menu.addEventListener("click", function (e) {
      if (e.target.tagName === "A") { menu.hidden = true; menuBtn.setAttribute("aria-expanded", "false"); }
    });
  }

  /* Đầu trang có viền khi cuộn xuống */
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 8); };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* Đo lường: chỉ đếm số lần bấm, không gửi tên, số điện thoại hay nội dung sức khỏe */
  function track(name) {
    try {
      if (typeof window.gtag === "function") {
        window.gtag("event", name);
        if (name === "dat_lich_xong" && window.ADS_DAT_LICH) window.gtag("event", "conversion", { send_to: window.ADS_DAT_LICH });
      }
      /* Cho Google Tag Manager: tạo trình kích hoạt "Sự kiện tùy chỉnh" theo đúng tên sự kiện */
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ event: name });
    } catch (e) {}
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a");
    if (!a) return;
    var h = a.getAttribute("href") || "";
    if (h.indexOf("tel:") === 0) track("bam_goi");
    else if (h.indexOf("zalo.me") !== -1) track("bam_zalo");
    else if (h.indexOf("google.com/maps") !== -1) track("bam_ban_do");
    else if (/dat-lich\.html/.test(h)) track("bam_dat_lich");
  });

  /* Video: tải ảnh bìa khi cuộn tới gần, mỗi lúc chỉ phát một video, đếm lượt bấm xem đầu tiên */
  var videos = document.querySelectorAll("video[data-poster]");
  var showPoster = function (v) { v.poster = v.getAttribute("data-poster"); };
  var seen = "IntersectionObserver" in window && new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { showPoster(e.target); seen.unobserve(e.target); } });
  }, { rootMargin: "600px" });
  videos.forEach(function (v) {
    if (seen) seen.observe(v); else showPoster(v);
    /* Nút phát lớn; thanh điều khiển của trình duyệt chỉ hiện sau khi bấm */
    var b = document.createElement("button");
    b.type = "button"; b.className = "video-play";
    b.setAttribute("aria-label", "Phát " + v.getAttribute("aria-label"));
    v.controls = false;
    v.parentNode.appendChild(b);
    b.addEventListener("click", function () {
      b.remove(); v.controls = true; v.focus();
      var p = v.play(); if (p && p.catch) p.catch(function () {});
    });
    v.addEventListener("play", function () {
      videos.forEach(function (o) { if (o !== v) o.pause(); });
      if (!v.counted) { v.counted = true; track("xem_video"); }
    });
  });

  function legacyCopy(t) {
    var ta = document.createElement("textarea");
    ta.value = t; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(ta);
  }
  function copyText(t) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t).catch(function () { legacyCopy(t); });
    legacyCopy(t); return Promise.resolve();
  }

  /* Bài tự kiểm tra: tính điểm ngay trên máy, không gửi đi đâu */
  document.querySelectorAll("form[data-quiz]").forEach(function (qf) {
    var box = qf.parentNode.querySelector("[data-quiz-result]");
    var err = qf.querySelector("[data-quiz-err]");
    var bands = JSON.parse(qf.getAttribute("data-bands"));
    var max = Number(qf.getAttribute("data-max"));
    var scaleName = qf.getAttribute("data-scale");
    var min = Number(qf.getAttribute("data-min") || 0);
    var scored = [].slice.call(qf.querySelectorAll("fieldset[data-score]"));
    var progN = qf.querySelector("[data-qp-n]");
    var progFill = qf.querySelector("[data-qp-fill]");
    var last = "";
    function progress() {
      var n = scored.filter(function (fs) { return fs.querySelector("input:checked"); }).length;
      if (progN) progN.textContent = n;
      if (progFill) progFill.style.width = (n / scored.length * 100) + "%";
      return n;
    }
    qf.addEventListener("change", function (e) {
      var fs = e.target.closest("fieldset");
      if (!fs) return;
      fs.classList.remove("is-missing");
      fs.classList.toggle("is-done", !!fs.querySelector("input:checked"));
      var n = progress();
      if (n === scored.length) err.hidden = true;
      /* Chọn xong một câu tính điểm thì đưa câu chưa trả lời kế tiếp lên giữa màn hình */
      if (e.target.type === "radio" && fs.hasAttribute("data-score")) {
        var next = scored.slice(scored.indexOf(fs) + 1).filter(function (x) { return !x.querySelector("input:checked"); })[0];
        if (next) setTimeout(function () {
          var r = next.getBoundingClientRect();
          if (r.top > window.innerHeight * 0.6 || r.top < 80) next.scrollIntoView({ block: "center", behavior: reduceMotion ? "auto" : "smooth" });
        }, 180);
      }
    });
    qf.addEventListener("submit", function (e) {
      e.preventDefault();
      var score = 0, miss = null;
      qf.querySelectorAll("fieldset[data-score]").forEach(function (fs) {
        var c = fs.querySelector("input:checked");
        if (!c) { fs.classList.add("is-missing"); miss = miss || fs; } else score += Number(c.value);
      });
      if (miss) { err.hidden = false; miss.scrollIntoView({ block: "center", behavior: reduceMotion ? "auto" : "smooth" }); return; }
      err.hidden = true;
      /* Câu đánh dấu: cộng điểm từng mục đã chọn; mục có data-flag là dấu hiệu cần khám sớm */
      var ticked = [].slice.call(qf.querySelectorAll("fieldset[data-score-check] input:checked"));
      var flags = [];
      ticked.forEach(function (x) {
        score += Number(x.value);
        if (x.getAttribute("data-flag")) flags.push(x.getAttribute("data-flag"));
      });
      var b = bands.filter(function (x) { return score >= x[0] && score <= x[1]; })[0] || bands[bands.length - 1];
      var level = flags.length ? "nang" : b[4];
      box.querySelector("[data-qr-score]").textContent = score;
      box.querySelector("[data-qr-title]").textContent = b[2];
      box.querySelector("[data-qr-text]").textContent = b[3];
      box.setAttribute("data-level", level);
      var mark = box.querySelector("[data-qr-mark]");
      if (mark) mark.style.left = ((score - min + 0.5) / (max - min + 1) * 100) + "%";
      box.querySelectorAll("[data-adv]").forEach(function (li) { li.classList.toggle("is-current", li.getAttribute("data-adv") === level); });
      var luc = [].map.call(qf.querySelectorAll('input[name="luc"]:checked'), function (x) { return x.value; });
      var extra = box.querySelector("[data-qr-extra]");
      var hint = "";
      if (luc.length) {
        var stress = luc.some(function (x) { return /ho hoặc|vận động/.test(x); });
        var urge = luc.some(function (x) { return /kịp/.test(x); });
        hint = stress && urge ? "Bạn bị rỉ cả khi gắng sức lẫn khi mắc tiểu gấp, gợi ý són tiểu hỗn hợp."
          : stress ? "Bạn bị rỉ khi ho, hắt hơi, vận động, gợi ý són tiểu do gắng sức."
          : urge ? "Bạn bị rỉ khi chưa kịp vào nhà vệ sinh, gợi ý són tiểu do tiểu gấp." : "";
      }
      if (flags.length) hint = (hint ? hint + " " : "") + "Cần lưu ý: " + flags.join(" ");
      extra.textContent = hint; extra.hidden = !hint;
      extra.classList.toggle("is-flag", flags.length > 0);
      last = "Kết quả tự kiểm tra " + scaleName + ": " + score + "/" + max + " điểm, " + b[2].toLowerCase() + "." +
        (luc.length ? " Rỉ nước tiểu khi: " + luc.join(", ").toLowerCase() + "." : "") +
        (ticked.length ? " Có: " + ticked.map(function (x) { return x.getAttribute("data-label"); }).join("; ").toLowerCase() + "." : "") +
        " Nhờ bác sĩ tư vấn giúp.";
      qf.hidden = true; box.hidden = false;
      box.querySelector("[data-qr-copied]").hidden = true;
      box.focus({ preventScroll: true });
      box.scrollIntoView({ block: "start", behavior: reduceMotion ? "auto" : "smooth" });
      track("lam_xong_tu_kiem_tra");
    });
    box.querySelector("[data-qr-zalo]").addEventListener("click", function () {
      copyText(last).then(function () {
        box.querySelector("[data-qr-copied]").hidden = false;
        track("bam_zalo");
        if (SITE.zalo) window.open(SITE.zalo, "_blank", "noopener");
      });
    });
    box.querySelector("[data-qr-again]").addEventListener("click", function () {
      qf.reset(); qf.hidden = false; box.hidden = true;
      scored.forEach(function (fs) { fs.classList.remove("is-done", "is-missing"); });
      progress();
      qf.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
    });
  });

  /* Hỏi bác sĩ ẩn danh */
  var ask = document.querySelector("form[data-ask]");
  if (ask) {
    ask.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = ask.cau_hoi.value.trim();
      var errA = ask.querySelector("[data-ask-err]");
      errA.hidden = !!q;
      if (!q) { ask.cau_hoi.focus(); return; }
      ask.querySelector("[data-ask-fail]").hidden = true;
      var data = { loai: "cau_hoi", cau_hoi: q, chuyen_khoa: ask.chuyen_khoa.value, zalo: ask.zalo.value.trim(), website: ask.website.value, nguon: nguon() };
      var btn = ask.querySelector('button[type="submit"]');
      var done = function (sel) {
        [].forEach.call(ask.children, function (el) { el.hidden = !el.hasAttribute(sel); });
        track("gui_cau_hoi");
      };
      if (SITE.calendarEndpoint) {
        btn.disabled = true; btn.textContent = "Đang gửi...";
        fetch(SITE.calendarEndpoint, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(data) })
          .then(function (r) { return r.json(); })
          .then(function (r) { if (!r || !r.ok) throw new Error("send"); done("data-ask-done"); })
          .catch(function () { ask.querySelector("[data-ask-fail]").hidden = false; btn.disabled = false; btn.textContent = "Gửi câu hỏi"; });
        return;
      }
      /* Chưa nối Google Apps Script: chép câu hỏi rồi mở Zalo */
      copyText("Câu hỏi cho bác sĩ" + (data.chuyen_khoa ? " (" + data.chuyen_khoa + ")" : "") + ": " + q).then(function () {
        done("data-ask-copy");
        if (SITE.zalo) window.open(SITE.zalo, "_blank", "noopener");
      });
    });
  }

  /* Thẻ chọn giờ ở trang chủ: hiện khung giờ của hôm nay và ngày mai, bấm là sang trang đặt lịch */
  var slotsFor = function (d) {
    var wk = SITE.weekend || [];
    return (wk.indexOf(d.getDay()) !== -1 && SITE.slotsWeekend ? SITE.slotsWeekend : SITE.slots) || [];
  };
  var ticket = document.querySelector("[data-ticket]");
  if (ticket && (SITE.slots || []).length) {
    var tDays = ticket.querySelector(".t-days");
    var tSlots = ticket.querySelector(".t-slots");
    var closedT = SITE.closed || [];
    var p2 = function (n) { return (n < 10 ? "0" : "") + n; };
    var iso = function (d) { return d.getFullYear() + "-" + p2(d.getMonth() + 1) + "-" + p2(d.getDate()); };
    var nowMin = function () { var n = new Date(); return n.getHours() * 60 + n.getMinutes() + 30; };
    var toMin = function (t) { var x = t.split(":"); return Number(x[0]) * 60 + Number(x[1]); };
    var wdT = ["Chủ nhật", "Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy"];
    var opts = [];
    for (var k2 = 0; k2 < 14 && opts.length < 3; k2++) {
      var dd = new Date(); dd.setDate(dd.getDate() + k2);
      if (closedT.indexOf(dd.getDay()) !== -1 || (SITE.closedDates || []).indexOf(iso(dd)) !== -1) continue;
      var free = slotsFor(dd).filter(function (t) { return k2 > 0 || toMin(t) > nowMin(); });
      if (!free.length) continue;
      var name = k2 === 0 ? "Hôm nay" : k2 === 1 ? "Ngày mai" : wdT[dd.getDay()];
      opts.push({ label: name + ", " + dd.getDate() + "/" + (dd.getMonth() + 1), iso: iso(dd), slots: free });
    }
    var showDay = function (idx) {
      tDays.querySelectorAll("button").forEach(function (b, j) { b.setAttribute("aria-pressed", String(j === idx)); });
      tSlots.innerHTML = "";
      opts[idx].slots.slice(0, 12).forEach(function (t) {
        var a = document.createElement("a");
        a.className = "t-slot";
        a.href = "dat-lich.html?ngay=" + opts[idx].iso + "&gio=" + encodeURIComponent(t);
        a.textContent = t;
        a.setAttribute("aria-label", "Đặt lịch " + opts[idx].label + " lúc " + t);
        tSlots.appendChild(a);
      });
      if (opts[idx].slots.length > 12) {
        var more = document.createElement("a");
        more.className = "t-slot";
        more.style.gridColumn = "1 / -1";
        more.href = "dat-lich.html?ngay=" + opts[idx].iso;
        more.textContent = "Xem thêm " + (opts[idx].slots.length - 12) + " khung giờ";
        tSlots.appendChild(more);
      }
    };
    if (opts.length) {
      opts.forEach(function (o, j) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "t-day";
        b.textContent = o.label;
        b.addEventListener("click", function () { showDay(j); });
        tDays.appendChild(b);
      });
      showDay(0);
    }
  }

  /* Các câu người bệnh nói: lần lượt sáng lên */
  var voices = document.querySelector("[data-cycle]");
  if (voices && !reduceMotion) {
    var items = voices.querySelectorAll("li");
    var i = 0;
    setInterval(function () {
      items[i].classList.remove("is-on");
      i = (i + 1) % items.length;
      items[i].classList.add("is-on");
    }, 1800);
  } else if (voices) {
    voices.querySelectorAll("li").forEach(function (li) { li.classList.add("is-on"); });
  }

  /* Hỏi đáp: mở một câu thì đóng câu khác */
  document.querySelectorAll("[data-accordion]").forEach(function (box) {
    box.addEventListener("toggle", function (e) {
      if (!e.target.open) return;
      box.querySelectorAll("details[open]").forEach(function (d) { if (d !== e.target) d.open = false; });
    }, true);
  });

  /* Thư viện hỏi đáp: lọc theo chuyên khoa, mở bài theo đường dẫn #bai-n */
  var qa = document.querySelector("[data-qa]");
  if (qa) {
    var chips = document.querySelectorAll(".chip");
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        chips.forEach(function (x) { x.classList.toggle("is-on", x === c); x.setAttribute("aria-pressed", String(x === c)); });
        var g = c.getAttribute("data-filter");
        qa.querySelectorAll(".qa").forEach(function (d) { d.hidden = !!g && d.getAttribute("data-group") !== g; });
      });
    });
    var openHash = function () {
      var el = location.hash && document.getElementById(location.hash.slice(1));
      if (el && el.tagName === "DETAILS") { el.open = true; el.scrollIntoView(); }
    };
    openHash();
    window.addEventListener("hashchange", openHash);
  }

  /* Đặt lịch */
  var form = document.getElementById("booking");
  if (!form) return;

  var wd = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
  var daysBox = document.getElementById("days");
  var slotsBox = document.getElementById("slots");
  var summary = document.getElementById("summary");
  var submit = document.getElementById("submit");
  var goiWrap = document.getElementById("goi-wrap");
  var closed = SITE.closed || [];
  var nDays = SITE.days || 7;
  var eveningFrom = SITE.eveningFrom || "17:00";
  var slotMs = (SITE.slotMinutes || 30) * 60000;
  var busy = [];          /* các khoảng bận lấy từ Google Calendar: [[bắt đầu, kết thúc], ...] tính bằng mili giây */
  var busyLoaded = false;

  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function dayLabel(d, idx) {
    var top = idx === 0 ? "Hôm nay" : idx === 1 ? "Mai" : wd[d.getDay()];
    return { slots: slotsFor(d), top: top, date: d.getDate() + "/" + (d.getMonth() + 1), iso: d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) };
  }

  var params = new URLSearchParams(location.search);
  var wantDay = params.get("ngay");
  var days = [], off = [];
  for (var k = 0, added = 0; added < nDays && k < 30; k++) {
    var d = new Date(); d.setDate(d.getDate() + k);
    if (closed.indexOf(d.getDay()) !== -1) continue;
    var info = dayLabel(d, k);
    if ((SITE.closedDates || []).indexOf(info.iso) !== -1) { off.push(info.date); continue; }
    days.push(info);
    added++;
  }
  var pick = days.some(function (x) { return x.iso === wantDay; }) ? wantDay : days[0].iso;
  days.forEach(function (info) {
    var lab = document.createElement("label");
    lab.className = "day";
    lab.innerHTML = '<input type="radio" name="ngay" value="' + info.iso + '"' + (info.iso === pick ? " checked" : "") + '><span><small>' + info.top + "</small><b>" + info.date + "</b></span>";
    daysBox.appendChild(lab);
  });
  if (off.length) {
    var offNote = document.createElement("p");
    offNote.className = "hint";
    offNote.textContent = "Phòng khám nghỉ ngày " + off.join(", ") + ".";
    daysBox.parentNode.appendChild(offNote);
  }

  function slotStart(iso, t) { return Date.parse(iso + "T" + t + ":00+07:00"); }
  function isTaken(iso, t) {
    var s = slotStart(iso, t), e = s + slotMs;
    return busy.some(function (b) { return b[0] < e && b[1] > s; });
  }

  function renderSlots() {
    var keep = (form.querySelector('input[name="gio"]:checked') || {}).value;
    slotsBox.innerHTML = "";
    var now = new Date();
    var isToday = form.ngay && form.ngay.value === days[0].iso && days[0].top === "Hôm nay";
    var eveningShown = false;
    var dayIso = (form.querySelector('input[name="ngay"]:checked') || {}).value;
    var cur = days.filter(function (x) { return x.iso === dayIso; })[0] || days[0];
    cur.slots.forEach(function (t) {
      if (t >= eveningFrom && !eveningShown) {
        eveningShown = true;
        var g = document.createElement("p");
        g.className = "slot-group";
        g.textContent = "Buổi tối";
        slotsBox.appendChild(g);
      }
      var hm = t.split(":");
      var past = isToday && (Number(hm[0]) * 60 + Number(hm[1])) <= now.getHours() * 60 + now.getMinutes() + 30;
      var taken = !past && isTaken(cur.iso, t);
      var lab = document.createElement("label");
      lab.className = "slot" + (taken ? " is-taken" : "");
      lab.innerHTML = '<input type="radio" name="gio" value="' + t + '"' + (past || taken ? " disabled" : "") + (t === keep && !past && !taken ? " checked" : "") + '><span' + (taken ? ' title="Đã có người đặt"' : "") + ">" + t + "</span>";
      slotsBox.appendChild(lab);
    });
    if (busyLoaded) {
      var note = document.createElement("p");
      note.className = "slots-note";
      note.textContent = "Giờ bị gạch là đã có người đặt.";
      slotsBox.appendChild(note);
    }
  }

  /* Lấy giờ đã kín từ Google Calendar của phòng khám */
  function loadBusy() {
    if (!SITE.calendarEndpoint) return Promise.resolve();
    return fetch(SITE.calendarEndpoint + (SITE.calendarEndpoint.indexOf("?") === -1 ? "?" : "&") + "days=" + nDays)
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d && d.ok && d.busy) { busy = d.busy; busyLoaded = true; renderSlots(); update(); }
      })
      .catch(function () { /* không lấy được thì vẫn cho đặt, phòng khám sẽ gọi xác nhận */ });
  }

  /* Đường dẫn để người bệnh tự lưu lịch hẹn vào Google Calendar của mình. Không ghi tên bệnh. */
  function gcalUrl(c) {
    var s = new Date(slotStart(c.day.iso, c.slot));
    var e = new Date(s.getTime() + slotMs);
    function f(d) {
      var v = new Date(d.getTime() + 7 * 3600000);
      return v.toISOString().replace(/[-:]/g, "").slice(0, 15);
    }
    var q = "action=TEMPLATE" +
      "&text=" + encodeURIComponent("Lịch hẹn tại " + (SITE.clinic || "phòng khám")) +
      "&dates=" + f(s) + "/" + f(e) +
      "&ctz=Asia/Ho_Chi_Minh" +
      "&location=" + encodeURIComponent(SITE.address || "") +
      "&details=" + encodeURIComponent("Đến đúng giờ là được khám. Muốn đổi giờ, gọi hoặc nhắn Zalo " + (SITE.telDisplay || "") + ".");
    return "https://calendar.google.com/calendar/render?" + q;
  }
  function setGcal(c) {
    document.querySelectorAll(".gcal-link").forEach(function (a) { a.href = gcalUrl(c); });
  }
  renderSlots();

  /* Chọn sẵn giờ từ đường dẫn: dat-lich.html?ngay=2026-12-01&gio=18:30 */
  var wantSlot = params.get("gio");
  if (wantSlot) {
    var sl = slotsBox.querySelector('input[name="gio"][value="' + wantSlot.replace(/[^0-9:]/g, "") + '"]');
    if (sl && !sl.disabled) sl.checked = true;
  }

  /* Chọn sẵn chuyên khoa hoặc gói từ đường dẫn: dat-lich.html?dv=1 hoặc ?goi=ten-goi */
  var radios = form.querySelectorAll('input[name="dich_vu"]');
  var dv = params.get("dv");
  var goi = params.get("goi");
  if (goi) {
    radios.forEach(function (x) { if (x.value === "Một gói khám") x.checked = true; });
    form.goi.value = goi;
  } else if (dv !== null && radios[Number(dv)]) {
    radios[Number(dv)].checked = true;
  }

  function current() {
    var dvVal = (form.querySelector('input[name="dich_vu"]:checked') || {}).value || "";
    var dayIso = (form.querySelector('input[name="ngay"]:checked') || {}).value || "";
    var day = days.filter(function (x) { return x.iso === dayIso; })[0];
    var slot = (form.querySelector('input[name="gio"]:checked') || {}).value || "";
    var goiText = form.goi.value ? form.goi.options[form.goi.selectedIndex].text : "";
    return { dv: dvVal, day: day, slot: slot, goi: goiText };
  }

  function update() {
    var c = current();
    goiWrap.hidden = c.dv !== "Một gói khám";
    var dayText = c.day ? (c.day.top + ", " + c.day.date) : "";
    summary.textContent = [c.goi && c.dv === "Một gói khám" ? c.goi : c.dv, dayText.toLowerCase(), c.slot].filter(Boolean).join(", ");
    submit.textContent = c.slot ? "Giữ khung giờ " + c.slot : "Giữ khung giờ";
  }

  form.addEventListener("change", function (e) {
    if (e.target.name === "ngay") renderSlots();
    if (e.target.name === "dong_y" && e.target.checked) document.getElementById("err-consent").hidden = true;
    if (e.target.name === "gio") { document.getElementById("err-slot").hidden = true; document.getElementById("err-taken").hidden = true; }
    update();
  });
  update();
  loadBusy().then(function () {
    if (!wantSlot) return;
    var again = slotsBox.querySelector('input[name="gio"][value="' + wantSlot.replace(/[^0-9:]/g, "") + '"]');
    if (again && !again.disabled) { again.checked = true; update(); }
  });

  function show(id) {
    ["b-form", "b-done", "b-manual"].forEach(function (x) { document.getElementById(x).hidden = x !== id; });
    window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var c = current();
    var phone = form.so_dien_thoai;
    var okSlot = !!c.slot;
    var okPhone = /[0-9]{8,}/.test(phone.value.replace(/[\s.+-]/g, ""));
    var okConsent = !form.dong_y || form.dong_y.checked;
    document.getElementById("err-slot").hidden = okSlot;
    document.getElementById("err-phone").hidden = okPhone;
    if (document.getElementById("err-consent")) document.getElementById("err-consent").hidden = okConsent;
    phone.setAttribute("aria-invalid", String(!okPhone));
    if (!okSlot) { slotsBox.scrollIntoView({ block: "center" }); return; }
    if (!okPhone) { phone.focus(); return; }
    if (!okConsent) { form.dong_y.focus(); return; }

    var dayText = c.day.top + ", " + c.day.date;
    var data = {
      dich_vu: c.dv,
      goi: c.goi,
      ngay: c.day.iso,
      gio: c.slot,
      ten_goi: form.ten_goi.value.trim(),
      so_dien_thoai: phone.value.trim(),
      tin_nhan_kin: form.tin_nhan_kin.checked ? "Có" : "Không",
      website: form.website ? form.website.value : "",
      dong_y: "Có",
      nguon: nguon()
    };
    setGcal(c);
    document.getElementById("err-send").hidden = true;
    document.getElementById("err-taken").hidden = true;

    /* Có Google Calendar: tạo sự kiện thẳng trong lịch của phòng khám */
    if (SITE.calendarEndpoint) {
      submit.disabled = true;
      submit.textContent = "Đang giữ chỗ...";
      fetch(SITE.calendarEndpoint, {
        method: "POST",
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: JSON.stringify(data)
      }).then(function (res) { return res.json(); }).then(function (r) {
        if (r && r.ok) {
          document.getElementById("done-slot").textContent = c.slot;
          document.getElementById("done-day").textContent = dayText;
          show("b-done");
          track("dat_lich_xong");
          return;
        }
        if (r && r.error === "taken") {
          document.getElementById("err-taken").hidden = false;
          return loadBusy();
        }
        if (r && r.error === "phone") { document.getElementById("err-phone").hidden = false; phone.focus(); return; }
        throw new Error("send");
      }).catch(function () {
        document.getElementById("err-send").hidden = false;
      }).then(function () {
        submit.disabled = false;
        update();
      });
      return;
    }

    if (SITE.formEndpoint) {
      submit.disabled = true;
      submit.textContent = "Đang gửi...";
      fetch(SITE.formEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(data)
      }).then(function (res) {
        if (!res.ok) throw new Error("send");
        document.getElementById("done-slot").textContent = c.slot;
        document.getElementById("done-day").textContent = dayText;
        show("b-done");
        track("dat_lich_xong");
      }).catch(function () {
        document.getElementById("err-send").hidden = false;
      }).then(function () {
        submit.disabled = false;
        update();
      });
      return;
    }

    /* Chưa gắn dịch vụ nhận form: soạn sẵn tin nhắn để người bệnh tự gửi */
    var text = "Đặt lịch khám: " + (c.goi || c.dv) + ", " + dayText + ", " + c.slot +
      ". Tên: " + (data.ten_goi || "(không ghi)") + ". SĐT: " + data.so_dien_thoai + ".";
    var ios = /iPhone|iPad|iPod/i.test(navigator.userAgent);
    document.getElementById("sms-link").href = "sms:" + (SITE.tel || "") + (ios ? "&" : "?") + "body=" + encodeURIComponent(text);
    document.getElementById("man-slot").textContent = c.slot;
    document.getElementById("man-day").textContent = dayText;
    show("b-manual");
    track("dat_lich_xong");
  });
})();
