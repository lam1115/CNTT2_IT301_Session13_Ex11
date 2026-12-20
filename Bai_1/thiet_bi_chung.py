"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    accounts_of = {}
    seen_pairs = set()

    for account_id, device_id in logins:
        account_id = account_id.strip().upper()
        device_id = device_id.strip().upper()

        pair = (account_id, device_id)

        if pair in seen_pairs:
            continue

        seen_pairs.add(pair)

        if device_id not in accounts_of:
            accounts_of[device_id] = []

        accounts_of[device_id].append(account_id)

    result = {}

    for device_id, accounts in accounts_of.items():
        if len(accounts) >= limit:
            result[device_id] = accounts

    return result


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    devices = shared_devices(logins, limit)

    result = []
    seen_accounts = set()

    for accounts in devices.values():
        for account_id in accounts:
            if account_id not in seen_accounts:
                seen_accounts.add(account_id)
                result.append(account_id)

    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    devices = shared_devices(logins, limit)

    if not devices:
        return ["Không có thiết bị đáng ngờ"]

    result = []

    for device_id, accounts in devices.items():
        line = (
            f"Thiết bị {device_id}: {len(accounts)} tài khoản "
            f"({', '.join(accounts)})"
        )
        result.append(line)

    return result


if __name__ == "__main__":
    logins = [
        ("KH001", "dev-a1"),
        ("KH002", "DEV-B7"),
        ("KH003", "DEV-A1"),
        ("KH001", "DEV-A1"),
        ("KH004", "DEV-A1 "),
        ("KH005", "DEV-C3"),
        ("KH002", "DEV-C3"),
        ("kh006", "DEV-B7"),
        ("KH005", "DEV-B7"),
    ]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)
