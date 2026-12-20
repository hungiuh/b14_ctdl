"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt)."""
    # raise NotImplementedError
    part = []
    waiting = []
    for customer , pick_up, drop_off in requests:
        route = route_of(pick_up, drop_off)
        
        self_request = False
        matched_index = -1
        
        for i in range(len(waiting)):
            wait_customer, wait_route = waiting[i]
            
            if wait_route == route:
                if wait_customer == customer:
                    self_request = True 
                else:
                    matched_index = i 
                break 
        if self_request:
            continue 
        if matched_index != -1:
            wait_customer, wait_route = waiting[matched_index]
            part.append((wait_customer, customer))
            waiting.pop(matched_index)
        else:
            waiting.append((customer, route))
    waiting_codes = [customer for (customer, _) in waiting]
    return (part, waiting_codes)

def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    waiting = []
    part = []
    activate_waiting = {}
    route_of_waiting = {}
    new_waiting_id = 0
    for customer , pick_up, drop_off in requests:
        route = route_of(pick_up, drop_off)
        
        if (customer, route) in activate_waiting:
            continue 
        if route in route_of_waiting:
            waiting_customer, waiting_id = route_of_waiting[route]
            
            if waiting_customer == customer:
                continue
        
        if route in route_of_waiting:
            waiting_customer, waiting_id = route_of_waiting[route]
            part.append((waiting_customer, customer))
            del activate_waiting[(waiting_customer, route)]
            del route_of_waiting[route]
        else:
            new_waiting_id += 1
            route_of_waiting[route] = (customer, new_waiting_id)
            activate_waiting[(customer, route)] = new_waiting_id
            waiting.append((customer, route, new_waiting_id))
    waiting_codes = []
    for customer, route, waiting_id in waiting:
        if activate_waiting.get((customer, route)) == waiting_id:
            waiting_codes.append(customer)
            
    return (part, waiting_codes)

def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    if waiting:
        lines.append("Còn chờ: " + ", ".join(waiting))
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
