CÀI SKILL SECURITY-REPORT CHO CODEX

Mở thư mục repo đã clone hoặc giải nén trong Codex rồi nhập một câu:
Hãy đọc file readme.txt và cài.

HƯỚNG DẪN CHO CODEX

Hãy thực hiện cài đặt cho tài khoản hiện tại, kiểm tra và báo kết quả. Không chỉ trình bày hướng dẫn. Thư mục nguồn là thư mục chứa readme.txt này. Không cần remote Git.

1. Kiểm tra Python 3.10 trở lên. Trên Windows thử python hoặc py -3. Trên macOS/Linux thử python3. Nếu thiếu, dùng trình quản lý gói tin cậy có sẵn để cài Python, pip và venv trong phạm vi được phép. Nếu cần quyền quản trị hoặc không thể tiếp tục, báo đúng trở ngại.

2. Chạy install.py trong thư mục nguồn bằng Python vừa kiểm tra. Ví dụ Windows dùng python install.py và macOS/Linux dùng python3 install.py. Không cài thư viện vào Python toàn hệ thống. Script tự tìm CODEX_HOME hoặc mặc định ~/.codex, chép các tệp cần thiết vào skills/security-report, tạo .venv riêng, cài ReportLab và xuất thử PDF bằng dữ liệu giả. Cần có mạng để tải thư viện nếu chưa có trong bộ nhớ đệm.

3. Nếu đã có bản khác ở đích, không ghi đè hoặc xóa bản cũ. Báo đường dẫn và các tệp khác biệt. Nếu thiếu font, tìm cặp TTF thường và đậm hỗ trợ tiếng Việt trên máy, đặt REPORT_FONT_REGULAR và REPORT_FONT_BOLD cho phiên cài rồi chạy lại. Ghi rõ cách dùng lại cặp font đó khi xuất PDF. Nếu thiếu tệp nguồn thì cần bản repo đầy đủ.

4. Chỉ báo thành công khi script kết thúc với mã 0, có dòng OK và có SKILL.md ở đích. Kiểm tra Gitleaks, Opengrep, Trivy, OSV-Scanner trong PATH hoặc SECURITY_TOOLS_DIR và báo riêng công cụ còn thiếu. Các công cụ này không đi kèm skill. Không quét dự án, gửi dữ liệu ra ngoài hay chỉnh Git trong lúc cài.

5. Trả lời ngắn gọn bằng tiếng Việt, nêu đường dẫn đã cài và kết quả thử PDF. Nhắc người dùng mở phiên Codex mới tại dự án và nhập:
$security-report Tạo báo cáo bảo mật PDF tiếng Anh cho nhánh hiện tại.
