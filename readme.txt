CÀI SKILL SECURITY-REPORT CHO CODEX

Mở thư mục repo đã clone hoặc giải nén trong Codex rồi nhập một câu:
Hãy đọc file readme.txt và cài.

HƯỚNG DẪN CHO CODEX

Hãy thực hiện cài đặt cho tài khoản hiện tại, kiểm tra và báo kết quả. Không chỉ trình bày hướng dẫn. Thư mục nguồn là thư mục chứa readme.txt này. Không cần remote Git.

1. Kiểm tra Python 3.10 trở lên. Trên Windows thử python hoặc py -3. Trên macOS/Linux thử python3. Nếu thiếu, dùng trình quản lý gói tin cậy có sẵn để cài Python, pip và venv trong phạm vi được phép. Nếu cần quyền quản trị hoặc không thể tiếp tục, báo đúng trở ngại.

2. Chạy install.py trong thư mục nguồn bằng Python vừa kiểm tra. Ví dụ Windows dùng python install.py và macOS/Linux dùng python3 install.py. Không cài thư viện vào Python toàn hệ thống. Script tự tìm CODEX_HOME hoặc mặc định ~/.codex, chép các tệp cần thiết vào skills/security-report, tạo .venv riêng, cài ReportLab và xuất thử PDF bằng dữ liệu giả. Sau đó script tự tải Gitleaks, Opengrep, Trivy và OSV-Scanner từ GitHub Releases, so khớp SHA-256 với tools.lock.json trước khi giải nén và kiểm tra phiên bản. Lần đầu cần mạng để tải thư viện và công cụ. Không thay đổi PATH. Hỗ trợ Windows x64, Linux và macOS x64/ARM64.

3. Nếu đã có bản khác ở đích, không ghi đè hoặc xóa bản cũ. Báo đường dẫn và các tệp khác biệt. Nếu thiếu font, tìm cặp TTF thường và đậm hỗ trợ tiếng Việt trên máy, đặt REPORT_FONT_REGULAR và REPORT_FONT_BOLD cho phiên cài rồi chạy lại. Ghi rõ cách dùng lại cặp font đó khi xuất PDF. Nếu thiếu tệp nguồn thì cần bản repo đầy đủ.

4. Chỉ báo thành công khi install.py kết thúc với mã 0, in đủ bốn dòng Verified và dòng OK, có SKILL.md cùng bốn công cụ tại .tools/bin/<tên>/<tên> trong thư mục skill (thêm .exe trên Windows). Nếu tải lỗi, kiểm tra kết nối rồi chạy lại. Không bỏ qua kiểm tra SHA-256 hoặc tự thay checksum. Không chạy quét dự án, gửi dữ liệu dự án hoặc chỉnh Git trong lúc cài.

5. Báo bằng tiếng Việt đường dẫn cài, phiên bản bốn công cụ và kết quả thử PDF. Bộ cài không tải trước bộ quy tắc hoặc cơ sở dữ liệu lỗ hổng. Nhắc người dùng mở phiên Codex mới tại dự án và nhập:
$security-report Tạo báo cáo bảo mật PDF tiếng Anh cho nhánh hiện tại.
