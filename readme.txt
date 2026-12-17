CÀI CẢ SECURITY-REPORT, SECURITY-RETEST VÀ SECURITY-REVIEW CHO CODEX

Mở thư mục repo đã clone hoặc giải nén rồi nhập:
Hãy đọc file readme.txt và cài.

HƯỚNG DẪN CHO CODEX

1. Thực hiện cài đặt cho tài khoản hiện tại từ thư mục chứa readme.txt. Kiểm tra Git, Python 3.10+, pip và venv. Nếu thiếu, dùng trình quản lý gói tin cậy trong phạm vi được phép. Kiểm tra CODEX_HOME, mặc định là ~/.codex.

2. Chạy một lần python install.py trên Windows (hoặc py -3 install.py) hay python3 install.py trên Linux/macOS. Không cần chạy bộ cài khác. Cần mạng khi chưa có cache. Hỗ trợ Windows x64, Linux và macOS x64/ARM64. Không cài thư viện toàn hệ thống.

3. Script tạo ba thư mục ngang hàng trong CODEX_HOME/skills:
   security-report: báo cáo gốc, môi trường .venv dùng chung và bốn công cụ đã xác minh.
   security-retest: đối chiếu mã nguồn hiện tại với từng mục trong báo cáo gốc.
   security-review: báo cáo HTML kèm đề xuất sửa, lưu tại D:\Report-html hoặc Documents/Report-html.
   Không xóa security-report khi còn dùng security-retest. Khi nâng cấp, tệp cũ khác nội dung được sao lưu trong CODEX_HOME/security-skill-backups. Nếu đích là repo Git riêng hoặc thư mục không nhận diện được, giữ nguyên và báo đường dẫn.

4. Bộ cài dùng dự án Git tạm để tạo PDF gốc rồi đọc lại và tạo PDF QA. Bộ cài cũng kiểm tra HTML bằng dữ liệu mẫu. Không rà soát dự án thật trong lúc cài. Không gửi dữ liệu dự án ra ngoài. Nếu thiếu font, dùng REPORT_FONT_REGULAR và REPORT_FONT_BOLD trỏ đến cặp TTF hợp lệ. Không bỏ qua lỗi SHA-256. Chỉ báo thành công khi mã thoát 0, có dòng OK, cả ba SKILL.md và bốn công cụ Gitleaks, Opengrep, Trivy, OSV-Scanner đã xác minh. Cơ sở dữ liệu và bộ quy tắc có thể cần tải riêng khi sử dụng.

5. Để quản trị viên cài OpenCodeReview CLI và cấu hình 9Router sau trên server theo bundled/security-review/readme.txt. Khi cài ba skill, không tự bật SECURITY_REVIEW_OCR, không yêu cầu key hoặc kết nối AI.

6. Báo bằng tiếng Việt kết quả cài và đường dẫn. Nhắc mở phiên Codex mới trong dự án. Ví dụ:
$security-report Tạo báo cáo bảo mật PDF tiếng Anh cho dự án.
$security-retest Kiểm tra lại từng lỗi sau khi Dev sửa và xuất PDF QA.
$security-review Review dự án và xuất HTML kèm đề xuất sửa.

Báo cáo gốc lưu ở D:\PDF và bản kiểm thử mới nhất ở D:\PDF-TEST. Khi không có ổ D khả dụng dùng hai thư mục tương ứng trong Documents.
