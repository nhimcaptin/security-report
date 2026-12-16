# Security Report

Skill cho Codex để tổng hợp kết quả rà soát bảo mật thành PDF tiếng Anh khổ A4 ngang. Mặc định chỉ xét mã nguồn và lịch sử Git. Skill hướng dẫn Codex xử lý bằng chứng. Script Python chỉ dựng PDF từ JSON đã lọc.

## Cài bằng một câu trong Codex

Mở thư mục repo đã clone hoặc giải nén, rồi nhập **Hãy đọc file readme.txt và cài.** Codex sẽ làm theo [readme.txt](readme.txt) để cài skill và chạy thử PDF.

## Cài đặt thủ công

Cần Git, Python 3.10 trở lên và Codex. Thay <REPO_URL> bằng URL Git hoặc đường dẫn đến bản sao local. Dùng thư mục đích chưa tồn tại để giữ nguyên các skill đang cài.

### Windows PowerShell

~~~powershell
$skill = Join-Path $HOME ".codex/skills/security-report"
git clone "<REPO_URL>" "$skill"
python -m pip install -r "$skill/requirements.txt"
~~~

### Linux và macOS

~~~sh
skill="$HOME/.codex/skills/security-report"
git clone "<REPO_URL>" "$skill"
python3 -m venv "$skill/.venv"
"$skill/.venv/bin/python" -m pip install -r "$skill/requirements.txt"
~~~

Nếu đặt CODEX_HOME, thay $HOME/.codex bằng đường dẫn đó. Mở phiên Codex mới trong dự án cần đánh giá. Khi dùng môi trường ảo, yêu cầu Codex chạy trình dựng PDF với Python trong .venv.

## Sử dụng

~~~text
$security-report Tạo báo cáo PDF cho nhánh hiện tại từ kết quả rà soát bảo mật.
$security-report Tổng hợp bằng chứng có sẵn, bao gồm package.json, bỏ qua package-lock.json.
~~~

- Công cụ kiểm tra được cung cấp riêng. Đặt Gitleaks, Opengrep, Trivy và OSV-Scanner trong PATH hoặc đặt biến SECURITY_TOOLS_DIR trỏ đến thư mục công cụ nội bộ. Chỉ cần công cụ phù hợp với phạm vi.
- Trình dựng PDF tự tìm Calibri trên Windows và DejaVu Sans trên Linux. Có thể đặt REPORT_FONT_REGULAR và REPORT_FONT_BOLD trỏ tới hai tệp TTF có hỗ trợ ngôn ngữ báo cáo.
- Xem [định dạng JSON và các cột](references/layout.md). Chạy từ thư mục skill với Python đã cài ReportLab.

~~~sh
python scripts/render.py input.json output.pdf
~~~

Đường dẫn PDF đầu ra phải chưa tồn tại. Chỉ dùng JSON đã loại bỏ thông tin bí mật. Lưu kết quả rà soát bên ngoài repo. Không commit tệp chứa dữ liệu khách hàng, khóa hoặc thông tin xác thực.

## Cập nhật

Trong thư mục skill đã clone, chạy git pull --ff-only rồi cài lại requirements.txt nếu phụ thuộc thay đổi. Mở phiên Codex mới để nhận bản cập nhật.

## Bảng XSS

Báo cáo có trang XSS riêng trong mọi phạm vi. Mỗi dòng mã cần rà soát có một hàng gồm mã tham chiếu, đường dẫn tệp, số dòng, mức độ, bằng chứng và trạng thái, lý do đánh giá, cách sửa và kiểm tra lại. Khi không đủ bằng chứng để xếp mức độ, bảng ghi UNRATED.

Xem mẫu trong references/layout.md. Để kiểm thử trình dựng PDF, cài thêm PyMuPDF trong môi trường phát triển rồi chạy python tests/test_xss.py.
