# Security Report

Skill cho Codex để tổng hợp kết quả rà soát bảo mật thành PDF tiếng Anh khổ A4 ngang. Mặc định chỉ xét mã nguồn và lịch sử Git. Skill hướng dẫn Codex xử lý bằng chứng. Script Python chỉ dựng PDF từ JSON đã lọc.

## Cài bằng một câu trong Codex

Mở thư mục repo đã clone hoặc giải nén, rồi nhập **Hãy đọc file readme.txt và cài.** Codex sẽ làm theo [readme.txt](readme.txt) để cài skill, chạy thử PDF và tự cài bốn công cụ.

## Cài đặt thủ công

Cần Git, Python 3.10 trở lên và Codex. Thay <REPO_URL> bằng URL Git hoặc đường dẫn đến bản sao local. Dùng thư mục đích chưa tồn tại để giữ nguyên các skill đang cài.

### Windows PowerShell

~~~powershell
$skill = Join-Path $HOME ".codex/skills/security-report"
git clone "<REPO_URL>" "$skill"
python "$skill/install.py"
~~~

### Linux và macOS

~~~sh
skill="$HOME/.codex/skills/security-report"
git clone "<REPO_URL>" "$skill"
python3 "$skill/install.py"
~~~

Nếu đặt CODEX_HOME, thay $HOME/.codex bằng đường dẫn đó. Mở phiên Codex mới trong dự án cần đánh giá. Khi dùng môi trường ảo, yêu cầu Codex chạy trình dựng PDF với Python trong .venv.

## Sử dụng

~~~text
$security-report Tạo báo cáo PDF cho nhánh hiện tại từ kết quả rà soát bảo mật.
$security-report Tổng hợp bằng chứng có sẵn, bao gồm package.json, bỏ qua package-lock.json.
~~~

- Bộ cài tải bản phát hành chính thức của [Gitleaks](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1), [Opengrep](https://github.com/opengrep/opengrep/releases/tag/v2.1.0), [Trivy](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0) và [OSV-Scanner](https://github.com/google/osv-scanner/releases/tag/v2.7.1). Phiên bản và SHA-256 được cố định trong tools.lock.json. Hỗ trợ Windows x64, Linux x64/ARM64 và macOS x64/ARM64. Đã kiểm thử thực tế trên Windows x64.
- Các tệp tải về nằm trong .tools/cache và được kiểm tra lại khi cài lần sau. Bộ cài chỉ thay .tools/bin sau khi cả bốn công cụ vượt qua kiểm tra. Thư mục này do bộ cài quản lý, không lưu tệp cá nhân ở đó. Không cần sửa PATH. Skill ưu tiên SECURITY_TOOLS_DIR nếu được đặt, sau đó dùng .tools/bin/<tên>/<tên> (thêm .exe trên Windows), rồi mới tìm trong PATH.
- Bộ cài kiểm tra phiên bản, không quét dự án hoặc tải trước cơ sở dữ liệu lỗ hổng và bộ quy tắc. Lần sử dụng đầu tiên có thể cần thêm dữ liệu.
- Trình dựng PDF tự tìm Calibri trên Windows và DejaVu Sans trên Linux. Có thể đặt REPORT_FONT_REGULAR và REPORT_FONT_BOLD trỏ tới hai tệp TTF có hỗ trợ ngôn ngữ báo cáo.
- Xem [định dạng JSON và các cột](references/layout.md). Chạy từ thư mục skill với Python đã cài ReportLab.

~~~sh
python scripts/render.py input.json output.pdf
~~~

Khi dùng skill, Codex lưu PDF trực tiếp vào D:\PDF và tạo thư mục nếu cần. Trên máy không dùng Windows hoặc không có ổ D ghi được, thư mục mặc định là ~/Documents/PDF. Bạn có thể chỉ định nơi lưu khác. Tên PDF trùng tên thư mục gốc dự án, ví dụ bup-summary-spfx.pdf. Khi xuất lại, Codex lưu bản trước vào archive/<thời gian>/ với cùng tên tệp. Tệp tạm và dữ liệu rà soát được lưu riêng.

Khi chạy render.py thủ công, đường dẫn PDF đầu ra phải chưa tồn tại. Chỉ dùng JSON đã loại bỏ thông tin bí mật. Lưu kết quả rà soát bên ngoài repo. Không commit tệp chứa dữ liệu khách hàng, khóa hoặc thông tin xác thực.

## Cập nhật

Trong thư mục skill đã clone, chạy git pull --ff-only rồi chạy lại install.py. Mở phiên Codex mới để nhận bản cập nhật.

## Bảng XSS

Chỉ tạo trang XSS khi có vị trí cần liệt kê. Nếu không có, ghi trạng thái đánh giá trong bảng tổng quan. Mỗi dòng mã cần rà soát có một hàng gồm mã tham chiếu, đường dẫn tệp, số dòng, mức độ, bằng chứng và trạng thái, lý do đánh giá, cách sửa và kiểm tra lại. Khi không đủ bằng chứng để xếp mức độ, bảng ghi UNRATED.

Xem mẫu trong references/layout.md. Để kiểm thử trình dựng PDF, cài thêm PyMuPDF trong môi trường phát triển rồi chạy python tests/test_xss.py.
