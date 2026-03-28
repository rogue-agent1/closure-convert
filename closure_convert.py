#!/usr/bin/env python3
"""Closure conversion for lambda expressions."""
def free_vars(expr):
    if isinstance(expr,str): return {expr} if expr.isalpha() else set()
    if isinstance(expr,(int,float)): return set()
    if isinstance(expr,tuple):
        op=expr[0]
        if op=="lambda": params=set(expr[1]);return free_vars(expr[2])-params
        if op=="let": return free_vars(expr[2])|(free_vars(expr[3])-{expr[1]})
        result=set()
        for child in expr[1:]: result|=free_vars(child)
        return result
    return set()
def closure_convert(expr,env=None):
    if env is None: env=set()
    if isinstance(expr,str): return expr
    if isinstance(expr,(int,float)): return expr
    if isinstance(expr,tuple):
        op=expr[0]
        if op=="lambda":
            params=expr[1];body=expr[2]
            fv=free_vars(expr)-env
            new_body=closure_convert(body,env|set(params))
            if fv:
                env_param="__env"
                return ("make-closure",("lambda",[env_param]+params,new_body),list(fv))
            return ("lambda",params,new_body)
        if op=="let":
            val=closure_convert(expr[2],env)
            body=closure_convert(expr[3],env|{expr[1]})
            return ("let",expr[1],val,body)
        return tuple(closure_convert(child,env) for child in expr)
    return expr
if __name__=="__main__":
    expr=("lambda",["x"],("+","x","y"))
    result=closure_convert(expr)
    print(f"Closure convert: {expr} => {result}")
    assert result[0]=="make-closure"
    expr2=("lambda",["x"],("+","x",1))
    result2=closure_convert(expr2)
    print(f"No free vars: {expr2} => {result2}")
    assert result2[0]=="lambda"
    print("Closure conversion OK")
