'''things to be taken care of ab(concatenation) a|b alternation 

a*,a+,a{n},a{x,y} repetition  


(a) subexpression , character matching 

'''

#parsing is mostly string to structure ...



REPEAT_LIMIT = 1000  


def parse_split(r,idx):
    '''r is the regex string and idx is the current parsing pos  this is used for a|b|c'''
    idx,prev = parse_concat(r,idx)
    while idx<len(r):
        if r[idx]==')':
            break
        assert r[idx] == '|',"BUG"
        idx,node = parse_concat(r,idx+1)
        prev = ('split',prev,node)
    return idx,prev


def parse_concat(r,idx):
    prev = None 
    while idx<len(r):
        if r[idx] in '|)':
            break
        idx,node = parse_node(r,idx)
        if prev is None :
            prev = node
        else:
            prev = ('cat',prev,node)

    return idx,prev

def parse_node(r,idx):
    ch = r[idx]
    idx+=1

    assert ch not in '|)'
    if ch == '(':
        idx,node = parse_split(r,idx)
        if idx<len(r) and r[idx]==')':
            idx+=1
        else:
            raise Exception("Unbalanced paranthesis")
    elif ch == '.':
        node = 'dot'
    elif ch in '*+{':
        raise Exception("Nothing to repeat")
    else:
        node = ch
    

    idx,node = parse_postfix(r,idx,node)
    return idx,node


# a*, a+ and so on 
def parse_postfix(r,idx,node):
    if idx==len(r) or r[idx] not in '*+{':
        return idx,node
    
    ch = r[idx]
    idx+=1
    if ch=='*':
        rmin,rmax = 0,REPEAT_LIMIT
    elif ch == '+':
        rmin,rmax = 1,REPEAT_LIMIT
    else:
        idx,i = parse_int(r,idx)
        if i is None:
            raise Exception("Expecting a integer")
        rmin=rmax = i

        # if there is second number like 6 in {3,6}

        if idx<len(r) and r[idx]==',':
            idx+=1  
            idx,j = parse_int(r,idx)
            rmax = j if (j is not None) else REPEAT_LIMIT
        

        if idx<len(r) and r[idx]=='}':
            idx+=1
        else:
            raise Exception("Unbalanced braces")
    if rmax<rmin:
        raise Exception("Minimum no of repitition shud be less than max repetition ")
    
    node = ('repeat',node ,rmin,rmax)
    return idx,node


def parse_int(r,idx):
    save = idx 
    while idx<len(r) and r[idx].isdigit():
        idx+=1
    return idx,int(r[save:idx]) if save !=idx else None 


def re_parse(r):
    idx,node = parse_split(r,0)
    if idx!=len(r):
        raise Exception("Couldnt parse properly")
    return node 


# assert re_parse('') is None 
assert re_parse('.') == 'dot'
assert re_parse('a')=='a'
assert re_parse('ab') == ('cat','a','b')
assert re_parse('a|b') == ('split','a','b')
assert re_parse('a+') == ('repeat','a',1,REPEAT_LIMIT)
assert re_parse('a{3,6}')==('repeat','a',3,6)
assert re_parse('a|bc')==('split','a',('cat','b','c'))

