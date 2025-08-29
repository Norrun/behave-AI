
def cascading_bool(return_on, *args):
    for arg in args:
        if return_on == arg:
            return arg
    return not return_on

def turnary(condition, on_true, on_false):
    if condition:
        return on_true
    return on_false