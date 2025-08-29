import functools



def exception_to_string(predicate=None,formatter=None):
    def decorate(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if predicate is not None and not predicate(e):
                    raise e
                if formatter is None:
                    return f"Error: {e}"
                return formatter(e)
        return wrapper
    return decorate

def exceptions_to_string(*ops):
    def decorate(func):
        def wrapper(*args, ** kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if len(ops) > 0:
                    for arg in args:
                        predicate, formatter = arg
                        if predicate is not None and not predicate(e):
                            continue
                        if formatter is not None:
                            return formatter(e)
                    raise e
                return str(e)
        
        return wrapper
    return decorate

                


   

def composer(*ops):
    def adder(opa, opb):
        def wrapper(*args ):
            a = opa(*args)
            if isinstance(a, (list, tuple, range)):
                return opb(*a)
            elif isinstance(a, dict):
                return opb(**a)
            return opb(a)
        return wrapper
    if len(ops) == 1:
        return ops[0]
    return adder(ops[0],composer(*ops[1:]))
        


                