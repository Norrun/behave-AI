 


def exceptions_to_string(predicate=None,formatter=None):
    def decorate(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if predicate is not None or not predicate(e):
                    raise e
                if formatter is None:
                    return f"Error: {e}"
                return formatter(e)
            
        return wrapper
    return decorate

def composer(modifyer, operation):
    def wrapper(*args, **kwargs):
        modifyed = modifyer(*args, **kwargs)
        if isinstance(modifyed, tuple):
            args1 = list(modifyed)
            return operation(*args1)
        return  operation(modifyed)
    return wrapper      
                