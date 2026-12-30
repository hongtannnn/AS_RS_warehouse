# HMI AS/RS – tạo tự động bằng TIA Openness

Đã import vào `HMI_RT_1` (WinCC RT Advanced, 1024×768):

| Loại | Tên |
|---|---|
| Màn hình | `ASRS_1_TongQuan`, `ASRS_2_BanDoKho`, `ASRS_3_DieuKhien`, `ASRS_4_KPI`, `ASRS_5_CauHinh`, `ASRS_6_Alarm` |
| Tag table | `ASRS_Tags` (88 tag): `DB_ASRS_*` → DB_ASRS, `IO_*` → tag PLC I/O. Tag `DB_SCADA_*` dùng lại của *Default tag table* |
| Tag table | `ASRS_Tags_DieuKhien` (4 tag): Paused, Stopping, Cmd.Pause, Cmd.Resume |
| Text list | `TL_BuocCrane`, `TL_ChienLuoc`, `TL_BatTat`, `TL_CoKhong`, `TL_TraiPhai` |

`Screen_1`, `Screen_2` cũ giữ nguyên. Bản sao lưu trước khi import: `BTL/ASRS_backup_truoc_import_HMI_20261219_151951.zap17`.

## Việc còn làm bằng tay trong TIA (Openness không hỗ trợ)

1. **Màn hình khởi động**: *HMI_RT_1 → Runtime settings → General → Start screen* = `ASRS_1_TongQuan`.
2. **Discrete alarms** (*HMI alarms*), trigger tag `DB_SCADA_Alarms_Word`:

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

3. **Alarm view** trên `ASRS_6_Alarm`: Toolbox → Controls → *Alarm view*, kéo vào khung nét đứt `Rect_5`.
   *Properties → Layout*: X 20, Y 98, W 596, H 562. *General → Display*: **Alarm buffer**, tick lớp **Errors** và **Warnings**. *Toolbar*: bật nút **Acknowledge**.
4. **Trend view** trên `ASRS_4_KPI`: Toolbox → Controls → *Trend view*, kéo vào khung `Rect_18`.
   *Layout*: X 358, Y 374, W 646, H 346. *Trend*: thêm 2 dòng, cả hai kiểu **Triggered by tag**, chu kỳ 1 s:
   - `DB_ASRS_KPI_Cycle_Last_s`, trục trái 0–60 s.
   - `DB_SCADA_FILL_PERCENT`, trục phải 0–100 %.
   *Time axis*: khoảng thời gian 10 phút.
5. (Tuỳ chọn, để lấy số liệu cho báo cáo) *Historical data*: thêm **Alarm log** và **Data log** kiểu CSV, ghi các tag KPI mỗi 1 s.
6. Compile HMI → chạy *Start simulation*.

> **Cảnh báo:** sau khi đã kéo Alarm view / Trend view tay, **không import lại** `ASRS_4_KPI.xml` và `ASRS_6_Alarm.xml` bằng `--Override`, vì sẽ mất 2 control này. Chỉ import các màn hình khác, hoặc kéo lại control sau khi import.

## Ghi chú
- Ô kệ đổi màu theo `RACK_LEFT/RIGHT[n]`: 0 trống, 1 hàng A, 2 hàng C, 3 đặt chỗ, 9 lỗi.
- Vị trí crane: nhãn cột `C1..C9 / I/O` và tầng `T1..T6` tô cam theo `Sts.Cur_Col` / `Sts.Cur_Lvl`.
- Thanh cảnh báo cuối mỗi màn hình: 8 ô sáng theo từng bit `Alarms_Word`.
- Các thời gian trong *Cấu hình* hiển thị bằng **ms** (kiểu Time của PLC).
- HMI dùng khoảng 220 PowerTag: mô phỏng không cần license, chạy RT thật cần license ≥ 512.

## Sửa và sinh lại
1. Sửa `gen_hmi.py` → `python gen_hmi.py` → `python preview.py` (ảnh xem trước bố cục trong `preview/`).
2. TIA đang mở project: `AsrsHmiTool.exe import generated --save-each` (tự sao lưu `.zap17`, ghi đè cùng tên).
3. `AsrsHmiTool.exe compile` để kiểm tra lỗi.
- Sau khi đã có Trend/Alarm view và data log: chỉ import thư mục riêng chứa màn hình 1, 2, 3, 5; không import lại `ASRS_Tags`.
- Không dùng animation di chuyển (Movement): Openness V17 làm TIA crash khi import.
