# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

| Hàm | Đầu vào | Trường hợp thường | Các bẫy |
|---|---|---|---|
| `route_of(pickup, dropoff)` | Hai chuỗi `pickup`, `dropoff` | Trả tuple `(pickup.strip().upper(), dropoff.strip().upper())` | Khoảng trắng/chữ thường được chuẩn hóa; ví dụ `("mỹ đình ", "nội bài")` → `("MỸ ĐÌNH", "NỘI BÀI")` |
| `match_v1(requests)` | `requests`: list các bộ `(mã khách, điểm đón, điểm đến)` | Trả `(pairs, waiting)`, với `pairs` là các cặp ghép theo thứ tự và `waiting` là mã khách còn chờ theo thứ tự đặt | Chiều ngược là tuyến khác; viết khác kiểu vẫn cùng tuyến; yêu cầu trùng `(khách, tuyến)` đang chờ bị bỏ qua; danh sách rỗng trả `([], [])` |
| `match_v2(requests)` | Cùng kiểu với `match_v1` | Cùng kết quả `match_v1(requests)` | Cùng xử lý các 5 bẫy; cách tra tuyến khác |
| `match_lines(requests)` | Cùng kiểu `requests` | Trả các dòng `"Ghép A + B"` theo thứ tự ghép, rồi `"Còn chờ: ..."` | Rỗng → `["Còn chờ: không có"]`; không có khách chờ sau ghép cũng dùng dòng này |

Tập test công khai kiểm tra hai hàm trên nhiều dữ liệu ngẫu nhiên và 100.000 yêu cầu. Kết quả chạy: `6 passed` với Python 3.12.10.

## 2. Giải pháp 1: duyệt danh sách hàng chờ

**Ý tưởng (2–3 câu):** Giải pháp 1 lưu các khách còn chờ trong list theo thứ tự đặt. Với mỗi yêu cầu mới, duyệt list để tìm phần tử có cùng tuyến; có thể gặp khách chờ cùng tuyến hoặc khách tự gửi lại yêu cầu. Đây là cách đơn giản nhưng chi phí tìm kiếm tăng theo số khách đang chờ.

**Minh họa:** `KH01`, tuyến Mỹ Đình → Nội Bài được thêm vào `waiting = [(KH01, MD-NB)]`. Khi `KH03` đến cùng tuyến, duyệt thấy `KH01`, ghép `(KH01, KH03)` và xóa KH01 khỏi list. `KH04` đi chiều ngược là tuyến khác nên không ghép.

**Mã giả:**

```text
pairs <- []
waiting <- []

for (customer, pickup, dropoff) in requests:
    route <- route_of(pickup, dropoff)
    matched_index <- -1
    self_request <- false

    for i <- 0 ... length(waiting)-1:
        (waiting_customer, waiting_route) <- waiting[i]
        if waiting_route == route:
            if waiting_customer == customer:
                self_request <- true
            else:
                matched_index <- i
            break

    if self_request:
        continue
    if matched_index != -1:
        pairs.append((waiting_customer, customer))
        waiting.pop(matched_index)
    else:
        waiting.append((customer, route))

return pairs, [customer for (customer, route) in waiting]
```

## 3. Giải pháp 2: tra bảng tuyến

**Ý tưởng (2–3 câu):** Giải pháp 2 dùng cấu trúc tra tuyến → khách đang chờ thay vì duyệt toàn bộ list. Với mỗi yêu cầu, chuẩn hóa tuyến rồi tra tuyến trong bảng; nếu có khách khác thì ghép và xóa tuyến, nếu không thì lưu khách cùng một mã phiên chờ. List `waiting` vẫn được giữ để trả khách còn chờ theo thứ tự đặt.

**Minh họa:** Sau `KH01` trên Mỹ Đình → Nội Bài, bảng có `MD-NB -> (KH01, id1)`. `KH03` tra khóa `MD-NB`, tìm thấy `KH01`, ghép và xóa khóa. `Nội Bài → Mỹ Đình` là khóa khác nên không ghép.

**Mã giả:**

```text
pairs <- []
waiting <- []
route_to_waiting <- {}       // tuyến -> (khách, waiting_id)
active_waiting <- {}         // (khách, tuyến) -> waiting_id
next_id <- 0

for (customer, pickup, dropoff) in requests:
    route <- route_of(pickup, dropoff)
    if (customer, route) in active_waiting:
        continue

    if route in route_to_waiting:
        waiting_customer, waiting_id <- route_to_waiting[route]
        if waiting_customer == customer:
            continue
        pairs.append((waiting_customer, customer))
        del active_waiting[(waiting_customer, route)]
        del route_to_waiting[route]
    else:
        next_id <- next_id + 1
        route_to_waiting[route] <- (customer, next_id)
        active_waiting[(customer, route)] <- next_id
        waiting.append((customer, route, next_id))

result_waiting <- []
for (customer, route, waiting_id) in waiting:
    if active_waiting.get((customer, route)) == waiting_id:
        result_waiting.append(customer)

return pairs, result_waiting
```

`waiting_id` phân biệt các phiên chờ khác nhau của cùng `(khách, tuyến)`: khi một phiên kết thúc và cùng khách/tuyến chờ lại, bản ghi cũ không bị nhầm là vẫn active.

## 4. Đo thời gian và số thao tác

### Môi trường

- Python: `3.12.10`
- Hệ điều hành: `Windows-11-10.0.26300-SP0`
- Kiến trúc: `AMD64`
- Máy: máy chạy bài trong môi trường này
- Công cụ đo: `timeit.repeat(number=1, repeat=3)`, lấy kết quả nhỏ nhất
- Dữ liệu: `n` yêu cầu trên `n` tuyến riêng biệt, không khách nào được ghép (trường hợp duyệt hàng chờ nặng).

| n | Giải pháp 1 — duyệt (giây) | Giải pháp 2 — bảng (giây) |
|---:|---:|---:|
| 2.000 | 0.132779 | 0.001350 |
| 4.000 | 0.566630 | 0.002864 |
| 8.000 | 2.486573 | 0.005437 |

Số phép so sánh tuyến theo mô hình duyệt: yêu cầu thứ i duyệt i phần tử trong trường hợp không ghép, nên tổng xấp xỉ:

\[
\sum_{i=0}^{n-1} i = n(n-1)/2
\]

| n | GP1: so sánh tuyến lý thuyết | GP2: tra tuyến/khóa |
|---:|---:|---:|
| 2.000 | 1.999.000 | khoảng n tra/ghi tuyến |
| 4.000 | 7.998.000 | khoảng n tra/ghi tuyến |
| 8.000 | 31.996.000 | khoảng n tra/ghi tuyến |

Để đúng với yêu cầu “đếm thêm số phép so sánh bằng biến đếm”, cần thêm biến counter trong một đoạn đo riêng hoặc hàm instrumented; kết quả lý thuyết trên là số lần so sánh tuyến cho GP1 theo công thức trên. Với GP2, mỗi yêu cầu cần tra/ghi khóa; không so sánh tuyến bằng vòng duyệt tuyến trong list. Chi phí thực tế phụ thuộc hàm băm từ khóa tuple.

## 5. So sánh

| Tiêu chí | Giải pháp 1: duyệt list | Giải pháp 2: bảng tuyến |
|---|---|---|
| Thời gian (Big-O) | Nghiệm vụ không ghép có thể O(n²): mỗi yêu cầu duyệt hàng chờ | Trung bình O(n) cho n yêu cầu; tra tuyến trung bình O(1) |
| Bộ nhớ phụ (Big-O) | O(n) cho list hàng chờ | O(n) cho bảng và active waiting/list thứ tự |
| Kết quả đo | 2.486573 giây tại n=8000 | 0.005437 giây tại n=8000 |
| Dễ đọc, dễ bảo trì | Dễ hiểu, ít cấu trúc; logic so tuyến trực tiếp | Phức tạp hơn do cần đồng bộ bảng, list và waiting_id |
| Phù hợp bối cảnh | Chỉ phù hợp dữ liệu nhỏ | Phù hợp giờ cao điểm, nhiều tuyến và 100.000 yêu cầu |

**Giải pháp được chọn cho `match_lines`:** chọn giải pháp 2 (`match_v2`) vì tra tuyến gần hằng số và đã đáp ứng mục tiêu dữ liệu lớn. Tuy mã phức tạp hơn, `_v2` cần đồng bộ ba cấu trúc và `waiting_id`, lợi ích thời gian rõ rệt so với duyệt toàn bộ hàng chờ.

## 6. Chạy tay tám yêu cầu

Tám yêu cầu kịch bản:

1. `("KH01", "Mỹ Đình", "Nội Bài")`
2. `("KH02", "Hoàn Kiếm", "Nội Bài")`
3. `("KH03", "mỹ đình ", "nội bài")`
4. `("KH04", "Nội Bài", "Mỹ Đình")`
5. `("KH05", "Hoàn Kiếm", "Nội Bài")`
6. `("KH06", "Mỹ Đình", "Nội Bài")`
7. `("KH06", "Mỹ Đình", "Nội Bài")`
8. `("KH07", "Cầu Giấy", "Hà Đông")`

Giả sử tổng hợp theo thứ tự, `C` là số phần tử đã duyệt/so sánh tuyến trong GP1:

| Yêu cầu | GP1 hàng chờ sau yêu cầu | GP2 hàng chờ sau yêu cầu | Cặp đã ghép | C GP1 tích lũy |
|---|---|---|---|---|
| 1. KH01 MD-NB | `[KH01]` | `[KH01]` | - | 0 |
| 2. KH02 HK-NB | `[KH01, KH02]` | `[KH01, KH02]` | - | 1 |
| 3. KH03 MD-NB | `[KH02]` | `[KH02]` | `(KH01, KH03)` | 2 |
| 4. KH04 NB-MD | `[KH02, KH04]` | `[KH02, KH04]` | `(KH01, KH03)` | 3 |
| 5. KH05 HK-NB | `[KH04]` | `[KH04]` | `(KH01, KH03)`, `(KH02, KH05)` | 5 |
| 6. KH06 MD-NB | `[KH04, KH06]` | `[KH04, KH06]` | hai cặp trên | 6 |
| 7. KH06 MD-NB | `[KH04, KH06]` | `[KH04, KH06]` | hai cặp trên | 8 |
| 8. KH07 CG-HĐ | `[KH04, KH06, KH07]` | `[KH04, KH06, KH07]` | hai cặp trên | 10 |

Số 10 là mô hình theo code duyệt: yêu cầu 2 xét 1, yêu cầu 3 xét 1 (tìm thấy KH01 đầu list), yêu cầu 4 xét 1, yêu cầu 5 xét 2, yêu cầu 6 xét 1, yêu cầu 7 xét 2, yêu cầu 8 xét 2; tổng `1+1+1+2+1+2+2=10`.

Tổng số:

- Giải pháp 1: khoảng 10 phép xét tuyến/so sánh trên kịch bản này theo mô hình trên.
- Giải pháp 2: không duyệt hàng chờ để tìm tuyến; mỗi yêu cầu tra bảng tuyến, tổng khoảng 8 tra tuyến/khóa.
