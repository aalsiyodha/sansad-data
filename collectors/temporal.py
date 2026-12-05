"""Lossless partial calendar dates and historical seat slots."""
import re
from datetime import date
from calendar import monthrange

def bounds(value):
    if value is None: return None
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?",value):
        raise ValueError("invalid partial date")
    parts=list(map(int,value.split("-")))
    y=parts[0]
    if len(parts)==1: return (date(y,1,1),date(y,12,31),"year")
    m=parts[1]
    if len(parts)==2: return (date(y,m,1),date(y,m,monthrange(y,m)[1]),"month")
    d=date(*parts)
    return (d,d,"day")

def interval(start,end):
    a,b=bounds(start),bounds(end)
    if a and b and a[0]>b[1]: raise ValueError("definitely reversed interval")
    return {"start_date":start,"end_date":end,"start_precision":a[2] if a else None,"end_precision":b[2] if b else None}

def seat_slot(edition,constituency,slot):
    if not edition or not constituency or type(slot) is not int or slot<1: raise ValueError("invalid seat slot")
    return (edition,constituency,slot)
