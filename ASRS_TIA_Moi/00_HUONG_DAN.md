# Hướng dẫn đưa chương trình AS/RS vào TIA Portal

Thư mục gồm:

| File | Nội dung |
|---|---|
| `01_ASRS_Types.udt` | 2 kiểu dữ liệu: `UDT_ASRS_Cell` (ô chứa), `UDT_ASRS_Order` (lệnh) |
| `02_DB_ASRS.db` | DB mới `DB_ASRS`: cấu hình, lệnh HMI, KPI, trạng thái, hàng đợi 20 lệnh, bản đồ 108 ô |
| `03_ASRS_Blocks.scl` | 8 FC tiện ích + 8 FB (Mode, Infeed, Orders, Crane, Outfeed, KPI, Alarms, Main) |
| `HMI_ThietKe.html` + `HMI_PNG/` | Thiết kế 6 màn hình HMI, ghi rõ biến cần gắn cho từng phần tử |

`DB_SCADA` cũ **không bị thay đổi**. Chương trình mới đọc và ghi đúng các biến đã có trong đó (RACK_LEFT/RIGHT, COUNT_*, FILL_PERCENT, Alarms_Word, Current_Task, Queue_Status, Cycle_Time, Total_Distance, Manual_*, Mode_Auto_Manual, Crane_Left/Right), nên các màn hình HMI bạn đã làm vẫn dùng được.

---

## Bước 0 – Sao lưu
*Project → Archive*, hoặc copy nguyên thư mục dự án ra chỗ khác trước khi import.

## Bước 1 – Dọn file Factory IO
Mở `AS_RS_warehouse.factoryio`, vào chế độ chỉnh I/O (bảng Sensors/Actuators, hoặc chuột phải từng thiết bị → Configuration) rồi:
- Bỏ **Forced** ở tất cả I/O. Đang bị ép: Target Position = 18, Moving-X/Z, các limit, Lift, càng Trái/Phải, 2 Loading Conveyor, 2 Roller Conveyor, Emitter, Remover.
- Bỏ **Open circuit** ở càng Trái/Phải và Middle Limit, bỏ **Short circuit** ở Loading Conveyor 0 và 1.
- Emitter: đặt *Min/Max time to emit* khoảng 0,5–1 s để mỗi xung 1 s chỉ ra đúng 1 kiện (tinh chỉnh thêm bằng `Cfg.T_Emit`).
- Lưu scene.

## Bước 2 – Import các khối
1. Trong cây PLC: **External source files → Add new external file** → chọn lần lượt 3 file `01`, `02`, `03`.
2. Chuột phải **`01_ASRS_Types.udt` → Generate blocks from source**.
3. Làm tương tự với `02_DB_ASRS.db`, `02b_DB_SCADA.db` (bản có Retain), sau đó `03_ASRS_Blocks.scl`. `FC1_IO_MAPPING` bản mới là `04_FC1_IO_MAPPING.xml`, nhập bằng `AsrsHmiTool.exe plcimport`. **Phải đúng thứ tự này**, vì các khối sau dùng kiểu và DB của khối trước.
4. Mở **OB1 (Main)**, thêm một network gọi `FB_ASRS_Main` và tạo instance DB `FB_ASRS_Main_DB`. Giữ nguyên lời gọi `FC1_IO_MAPPING` vì FC này vẫn lo RUN/RESET của Factory IO và Axis_X/Z cho HMI.
5. **Compile → Software (rebuild all)**.

Nếu compile báo lỗi, chụp màn hình cửa sổ *Info → Compile* gửi mình để sửa. Code chưa được biên dịch thử trên TIA thật nên có thể còn vài chỗ phải chỉnh cú pháp.

> Code dùng địa chỉ tuyệt đối (`%I0.3`, `%Q0.4`, `%ID30`…) và tag `"Crane_Position"` (%QD30). TIA sẽ tự hiển thị lại thành tên tag trong bảng tag hiện có của bạn.

## Bước 3 – Sửa và bổ sung HMI
Xem `HMI_ThietKe.html` (mở bằng trình duyệt) hoặc các ảnh trong `HMI_PNG/`.
1. **Alarms_Word**: sửa trigger bit cho 3 alarm đã có, rồi thêm 5 alarm còn lại:

   | Bit | Nội dung | Lớp |
   |---|---|---|
   | 0 | LỖI: Kẹt ngàm gắp Crane! | Errors |
   | 1 | LỖI: Truyền động crane | Errors |
   | 2 | LỖI: Vị trí crane | Errors |
   | 3 | LỖI: Tắc nghẽn trạm băng tải I/O! | Errors |
   | 4 | LỖI: Xung đột nhiệm vụ | Warnings |
   | 5 | Kho đầy – không còn ô phù hợp | Warnings |
   | 6 | Dừng khẩn cấp | Errors |
   | 7 | Mã hàng không hợp lệ | Warnings |

2. **Bản đồ kho**: mỗi ô dùng animation *Appearance* theo giá trị 0 Trống / 1 Hàng A / 2 Hàng C / 3 Đặt chỗ / 9 Lỗi.
3. **Các nút lệnh mới** (`DB_ASRS.Cmd.*`, `DB_SCADA.Manual_Store_Cmd`) dùng sự kiện *Press → SetBit*. PLC tự xoá bit sau khi xử lý.
4. **Mode_Auto_Manual**: quy ước **TRUE = AUTO**. Nếu HMI của bạn đang dùng ngược lại thì đổi text list hiển thị.
5. **Manual_Rack_Select**: quy ước **FALSE = kệ trái, TRUE = kệ phải**.
6. **Text list "Bước crane"** cho `DB_ASRS.Sts.Crane_State`: 0 Sẵn sàng · 20 Đi tới điểm lấy · 21 Càng ra (lấy) · 22 Nâng hàng · 23 Thu càng (lấy) · 30 Đi tới điểm đặt · 31 Chờ trạm xuất · 32 Càng ra (đặt) · 33 Hạ hàng · 34 Thu càng (đặt) · 40 Hoàn thành · 90 LỖI.
7. Thêm 3 màn hình mới: KPI & Thí nghiệm, Cấu hình, Alarm.
8. **Các nút vận hành** (từ bản 25/12/2026):
   - **STOP** (`HMI_STOP`): dừng cuối chu trình. Crane làm nốt lệnh, về trạm I/O rồi dừng. Factory IO không bị tắt, hàng giữ nguyên.
   - **TẠM DỪNG / TIẾP TỤC** (`Cmd.Pause` / `Cmd.Resume`): giữ nguyên bước đang làm. Crane đang di chuyển sẽ chạy nốt tới ô đích. Bấm STOP khi đang tạm dừng thì dừng luôn tại chỗ; START sẽ làm tiếp.
   - **RESET FIO** (`HMI_RESET`): giữ 2 giây. Xoá scene, bản đồ kho và hàng đợi. Để xác nhận lỗi, dùng **Xác nhận lỗi** (`Cmd.Ack`).
9. **Mất điện PLC**: bản đồ kho, hàng đợi, KPI, cấu hình được giữ (VAR RETAIN). Có điện lại, hệ thống ở trạng thái dừng. Nếu crane còn lệnh dở thì báo lỗi "Vị trí": *Xác nhận lỗi* + START để làm lại, hoặc *Huỷ lệnh lỗi*.

## Bước 4 – Chạy thử theo thứ tự
1. Download PLC (PLCSIM), mở Factory IO, chọn driver *Siemens S7-PLCSIM*, bấm Connect.
2. **Hiệu chỉnh vị trí I/O.** Ở chế độ Manual, quan sát crane khi `Crane_Position = 55`: nếu crane đứng đúng trước 2 băng tải thì giữ nguyên `Cfg.Pos_IO = 55`; nếu không, đổi `Cfg.Pos_IO` cho đúng. Kiểm tra càng **trái** lấy được hàng ở trạm nhập và càng **phải** đặt được ở trạm xuất. Nếu ngược thì đổi `Cfg.Infeed_Side` / `Cfg.Outfeed_Side`.
3. **Đo thời gian và bước** di chuyển 1 cột và 1 tầng, nhập vào `Cfg.T_Col`, `Cfg.T_Lvl`, `Cfg.Pitch_X`, `Cfg.Pitch_Z`. Các số này quyết định quãng đường và cách chia vùng A.
4. **Chạy nhập.** Chọn AUTO, bấm START. Emitter ra 1 kiện, băng tải dừng ở S0, crane cất hàng, bản đồ đổi màu, COUNT_IMPORT tăng.
5. **Chạy xuất.** Bấm *Xuất 1 hàng A*. Crane lấy hàng đặt sang trạm xuất, băng tải ra chạy, Remover xoá kiện, COUNT_EXPORT tăng.
6. **Thử lệnh tay.** Chọn kệ, nhập số ô, bấm *Thực thi*.
7. **Gây lỗi bằng Factory IO** và kiểm tra alarm tương ứng:

   | Thao tác trong Factory IO | Alarm phải hiện |
   |---|---|
   | Open circuit trên Forks Left | Kẹt ngàm gắp (bit 0) |
   | Force Moving-X = False rồi ra lệnh di chuyển | Lỗi truyền động (bit 1) |
   | Force Moving-X = True | Lỗi vị trí (bit 2) |
   | Tắt Remover, hoặc Force Diffuse Sensor 2 = True | Tắc nghẽn I/O (bit 3) |
   | Lệnh tay vào ô đang đặt chỗ | Xung đột nhiệm vụ (bit 4) |
   | Nhấn E-Stop | Dừng khẩn cấp (bit 6) |

   Sau khi gỡ lỗi trong Factory IO, bấm **Xác nhận lỗi**: crane sẽ thử lại đúng bước vừa lỗi. Nếu muốn bỏ lệnh thì bấm **Huỷ lệnh lỗi**.

## Bước 5 – Thí nghiệm so sánh chiến lược (cho báo cáo)
Mỗi lượt chạy:
1. Bấm RESET FIO (kho trống) → Reset KPI.
2. Chọn `Strategy_Sel` (1 Ngẫu nhiên, 2 Gần nhất, 3 ABC) và Dual command (bật/tắt).
3. Bật kịch bản: 60 nhập, 40 xuất, xuất sau 20 lệnh nhập, chu kỳ 20 s, 80 % hàng A, Seed 12345.
4. Bấm START, chờ đủ 100 lệnh, rồi ghi lại các KPI: chu kỳ TB/min/max, quãng đường/lệnh, năng suất, thời gian chờ TB, mức sử dụng crane.
5. Lặp lại 2–3 lượt cho mỗi cấu hình. Lưu ý loại hàng do Emitter của Factory IO sinh ngẫu nhiên, nên kết quả giữa các lượt sẽ dao động.

Bảng tổng hợp đề xuất cho báo cáo:

| Cấu hình | Chu kỳ TB (s) | Quãng đường/lệnh (m) | Năng suất (lệnh/h) | Chờ TB (s) | Sử dụng crane (%) |
|---|---|---|---|---|---|
| S1 Ngẫu nhiên | | | | | |
| S2 Gần nhất | | | | | |
| S3 ABC | | | | | |
| S3 ABC + Dual | | | | | |

## Các giả định cần kiểm tra
- Vị trí 55 là điểm I/O, càng trái ứng với trạm nhập, càng phải ứng với trạm xuất (sửa được trong `Cfg`).
- Đánh số ô: ô n → cột = (n−1) mod 9 + 1, tầng = (n−1) div 9 + 1, cột 1 gần trạm I/O.
- Khi tắt cả 2 lệnh càng Trái/Phải, càng tự về giữa (Middle Limit). Nếu Factory IO không tự đưa càng về giữa, bước "Thu càng" sẽ báo Kẹt ngàm, khi đó gửi mình để sửa.
- E-Stop của Factory IO là tiếp điểm thường đóng (`Cfg.EStop_NC = TRUE`).
- Mã Vision (chế độ *Detects all numerical*): **4 = hàng xanh lá → hàng A (xuất nhanh)**, 1 = hàng lam → hàng C. Mặc định `Cfg.Code_Fast = 4`; đặt 0 nếu muốn PLC tự học mã đầu tiên gặp được.
