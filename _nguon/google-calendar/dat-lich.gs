/**
 * Nhận lịch đặt từ website và ghi vào Google Calendar của phòng khám.
 *
 * Cách cài: xem mục "Nối đặt lịch với Google Calendar" trong README.md.
 * Tóm tắt: dán toàn bộ tệp này vào script.google.com, sửa phần CẤU HÌNH,
 * bấm Triển khai > Ứng dụng web, "Thực thi với tư cách: Tôi", "Ai có quyền truy cập: Bất kỳ ai".
 *
 * Script làm hai việc:
 *  - GET  : trả về các khoảng thời gian đã bận trong lịch (chỉ giờ bắt đầu, giờ kết thúc,
 *           không có tên hay nội dung sự kiện) để website làm mờ khung giờ đã có người đặt.
 *  - POST : kiểm tra khung giờ còn trống rồi tạo sự kiện mới trong lịch.
 */

// ------------------------------------------------------------ CẤU HÌNH
var CALENDAR_ID = 'primary';   // 'primary' là lịch chính của tài khoản. Muốn dùng lịch riêng thì dán ID lịch vào đây.
var SLOT_MINUTES = 30;         // Mỗi lượt khám kéo dài bao nhiêu phút.
var MAX_DAYS_AHEAD = 30;       // Chỉ nhận lịch trong bao nhiêu ngày tới.
var TZ_OFFSET = '+07:00';      // Múi giờ Việt Nam.
var NOTIFY_EMAIL = '';         // Điền email để nhận thư mỗi khi có lịch mới. Để trống thì không gửi.
var EVENT_COLOR = CalendarApp.EventColor.PALE_GREEN;
// ------------------------------------------------------------

function calendar_() {
  return CALENDAR_ID === 'primary' ? CalendarApp.getDefaultCalendar() : CalendarApp.getCalendarById(CALENDAR_ID);
}

/** Sự kiện có giờ cụ thể. Sự kiện cả ngày (ngày lễ, ghi chú) không chặn khung giờ. */
function timedEvents_(cal, from, to) {
  return cal.getEvents(from, to).filter(function (ev) { return !ev.isAllDayEvent(); });
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function slotStart_(ngay, gio) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(ngay) || !/^\d{2}:\d{2}$/.test(gio)) return null;
  var d = new Date(ngay + 'T' + gio + ':00' + TZ_OFFSET);
  return isNaN(d.getTime()) ? null : d;
}

/**
 * Lưu câu hỏi ẩn danh vào bảng tính "Câu hỏi từ website" trong Google Drive của bạn.
 * Lần đầu có câu hỏi, script tự tạo bảng tính. Có NOTIFY_EMAIL thì gửi thêm thư báo.
 */
function saveQuestion_(data) {
  var q = String(data.cau_hoi || '').trim().slice(0, 1500);
  if (!q) return json_({ ok: false, error: 'empty' });
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) return json_({ ok: false, error: 'busy_server' });
  try {
    var props = PropertiesService.getScriptProperties();
    var id = props.getProperty('QUESTION_SHEET_ID');
    var ss = id ? SpreadsheetApp.openById(id) : null;
    if (!ss) {
      ss = SpreadsheetApp.create('Câu hỏi từ website');
      ss.getSheets()[0].appendRow(['Thời gian', 'Chuyên khoa', 'Câu hỏi', 'Số Zalo (nếu có)', 'Đã trả lời']);
      props.setProperty('QUESTION_SHEET_ID', ss.getId());
    }
    var zalo = String(data.zalo || '').replace(/[^\d+]/g, '').slice(0, 15);
    // Thêm dấu ' để bảng tính không hiểu nội dung là công thức
    ss.getSheets()[0].appendRow([new Date(), String(data.chuyen_khoa || '').slice(0, 60), "'" + q, zalo ? "'" + zalo : '', '']);
    if (NOTIFY_EMAIL) {
      MailApp.sendEmail(NOTIFY_EMAIL, 'Câu hỏi mới từ website', q + (zalo ? '\n\nZalo: ' + zalo : '') + '\n\n' + ss.getUrl());
    }
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

/** GET ?days=7 : các khoảng bận từ bây giờ đến hết số ngày. */
function doGet(e) {
  var days = Math.min(Number((e && e.parameter && e.parameter.days) || 7), MAX_DAYS_AHEAD);
  var now = new Date();
  var end = new Date(now.getTime() + (days + 1) * 24 * 3600 * 1000);
  var busy = timedEvents_(calendar_(), now, end).map(function (ev) {
    return [ev.getStartTime().getTime(), ev.getEndTime().getTime()];
  });
  return json_({ ok: true, busy: busy });
}

/** POST (nội dung JSON): tạo sự kiện nếu khung giờ còn trống. */
function doPost(e) {
  var data;
  try {
    data = JSON.parse(e.postData.contents);
  } catch (err) {
    return json_({ ok: false, error: 'bad_request' });
  }

  // Ô ẩn chống máy tự gửi: người thật không điền ô này.
  if (data.website) return json_({ ok: true });

  // Câu hỏi ẩn danh từ trang Hỏi đáp
  if (data.loai === 'cau_hoi') return saveQuestion_(data);

  var phone = String(data.so_dien_thoai || '').replace(/[^\d+]/g, '');
  if (phone.replace(/\D/g, '').length < 8) return json_({ ok: false, error: 'phone' });

  var start = slotStart_(String(data.ngay || ''), String(data.gio || ''));
  if (!start) return json_({ ok: false, error: 'time' });
  var now = new Date();
  if (start.getTime() < now.getTime() || start.getTime() > now.getTime() + MAX_DAYS_AHEAD * 24 * 3600 * 1000) {
    return json_({ ok: false, error: 'time' });
  }
  var end = new Date(start.getTime() + SLOT_MINUTES * 60 * 1000);

  var lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) return json_({ ok: false, error: 'busy_server' });
  try {
    var cal = calendar_();
    if (timedEvents_(cal, start, end).length > 0) return json_({ ok: false, error: 'taken' });

    var name = String(data.ten_goi || '').slice(0, 60) || 'Khách';
    var lines = [
      'Tên gọi: ' + name,
      'Số điện thoại: ' + phone,
      'Muốn khám về: ' + String(data.dich_vu || ''),
      data.goi ? 'Gói: ' + String(data.goi) : '',
      'Tin nhắn xác nhận không ghi tên bệnh: ' + String(data.tin_nhan_kin || ''),
      '',
      'Đặt qua website lúc ' + Utilities.formatDate(now, 'Asia/Ho_Chi_Minh', 'HH:mm dd/MM/yyyy') + '. Nhớ gọi xác nhận.'
    ].filter(function (x) { return x !== ''; });

    var ev = cal.createEvent('Lịch khám: ' + name + ' (' + phone + ')', start, end, {
      description: lines.join('\n')
    });
    try { ev.setColor(EVENT_COLOR); } catch (err) {}
    ev.addPopupReminder(30);

    if (NOTIFY_EMAIL) {
      MailApp.sendEmail(NOTIFY_EMAIL, 'Lịch khám mới ' + data.gio + ' ngày ' + data.ngay, lines.join('\n'));
    }
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}
