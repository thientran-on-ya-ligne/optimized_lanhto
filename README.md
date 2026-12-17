## Project
Tool MCP, tính toán và chọn dữ liệu đầu vào tối ưu cho lanh tô

!! Cần có excel đã cài sẵn trên windows !!

Mục tiêu:	- Tạo file test nhưng code làm tiền đề cho dự án tiếp theo
		- File cần gọi được chương trình tính toán riêng (Solver)
		- File có thể xuất và nhận dữ liệu
		- File có thể triển khai mô hình học máy để tối ưu kết quả
		(hiện tối ưu để đạt gần giới hạn nhất, không phải tối ưu chi phí)
		tối ưu chi phí cần đơn giá vật liệu
		- File ưu tiên độ chính xác, tăng hiệu năng
		(tăng tốc xử lí, giảm tài nguyên tính toán)
		- Bỏ qua kiểm tra ép mặt, võng và kiểm tra cắt nhằm đạt tiến độ
		bổ sung sau


## Cấu trúc thư mục
```text
AI_Test_lanhto_CDC/
├── optimized_lanhto/      # repository git
├── Calcul_lanhto.xlsx     # solver tính toán lanh tô
├── lanh_to_tinh_toan.py   # file python xử lý tối ưu
├── loop_ml.csv            # dữ liệu đầu vào cho vòng lặp tối ưu
├── model_final.xlsx       # file tương tự solver với dữ liệu đã tối ưu
├── requirements.txt
└── README.md
```


## Cài đặt
    python -m venv .venv
    source .venv/bin/activate
    .venv\Scripts\activate
    pip install -r requirements.txt


## Workflow
1. Tạo solver cho lanh tô theo tcvn đặt tại calcul_lanhto.xlsx
2. EDA - hiểu tham số đầu vào đầu ra, quyết định tham số nào sẽ là siêu tham số được tối ưu trong python
3. Tạo python có thể nhận và xuất dữ liệu, gọi excel làm việc và chạy machine learning để tối ưu hóa siêu tham số
4. Debug, thêm tính năng, tối ưu hóa hiệu năng machine learning model (tăng khả năng tìm kiếm tối ưu toàn cục, giảm thời gian xử lí)
5. Đóng gói file, cập nhật github

## Workflow_file
1. Calcul_lanhto.xlsx nhận bộ dữ liệu cứng
2. Python khởi chạy, nhập dữ liệu từ Calcul_lanhto.xlsx
3. Python gọi excel và giữ ứng dụng mở cho toàn bộ vòng lặp tối ưu
4. Tối ưu hóa phase 1 bằng framework Optuna áp dung thuật toán tìm kiếm QMC để đảm bảo phủ đều mẫu thử
5. Tối ưu hóa phase 2 bằng framework Optuna áp dung thuật toán tìm kiếm TPE(OBs) để đảm bảo tìm được tối ưu toàn cục với hiệu năng cao nhất
6. Sau khi hàm mất mát đạt tối thiểu hoặc đạt giới hạn vòng lặp. Xuất file modal_final.xlsx có cấu trúc tương tự calcul_lanhto.xlsx với bộ tham số tối ưu


## Quy ước làm việc
- Không sửa sheet Calcul_blackbox trong file excel dữ liệu
- Sửa tham số đầu vào cứng trong sheet Calcul, file Calcul_lanhto.xlsx, chọn tham số mềm 
- Sửa bộ dữ liệu đầu vào trong file python, giá trị bê tông và thép bắt buộc lấy trong tcvn
- Có thể chọn vòng lặp tùy ý cho Optuna. Vòng lăp startup_trials nên thay đổi theo tổng vòng lặp nhằm tối ưu kết quả



## Quy ước làm việc
- Không sửa sheet Calcul_blackbox trong file excel dữ liệu
- Sửa tham số đầu vào cứng trong sheet Calcul, file Calcul_lanhto.xlsx, chọn tham số mềm 
- Sửa bộ dữ liệu đầu vào trong file python, giá trị bê tông và thép bắt buộc lấy trong tcvn
- Có thể chọn vòng lặp tùy ý cho Optuna. Vòng lăp startup_trials nên thay đổi theo tổng vòng lặp nhằm tối ưu kết quả
