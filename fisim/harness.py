def dissect_dict(d):
    result = d["result"]
    if d["errcode"] != "":
        return "crash"
    if result[1] == 0:
        return "hang"
    if result[2] != 0 or result[0] != 0:
        return "bypass"
    if result[3] != 2:
        return "counter"
    else:
        return "no effect"
