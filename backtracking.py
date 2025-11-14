from parser import re_parse

def match_backtrack(node, text , idx):
    if node is None:
        yield idx 
    elif node == 'dot':
        if idx<len(text):
            yield idx+1  # a.b  
    elif isinstance(node,str):
        assert len(node)==1   # just 1 character or smthng like that 
        if idx<len(text) and text[idx]==node:
            yield idx+1
    elif node[0]=='cat':
        yield from match_backtrack_concat(node,text,idx)
    elif node[0]=='split':
        yield from match_backtrack(node[1],text,idx)
        yield from match_backtrack(node[2],text,idx)
    elif node[0]=='repeat':
        yield from match_backtrack_repeat(node,text,idx)
    else:
        assert not 'reachable'



def match_backtrack_concat(node,text,idx):
    met = set()
    for i in match_backtrack(node[1],text,idx):
        if i in met:
            continue # this is like duplication thing 
        met.add(i)
        yield from match_backtrack(node[2],text,i)




def match_backtrack_repeat(node,text,idx):
    _,node,rmin,rmax = node
    output = []


    if rmin==0:
        output.append(idx)  # dont have to match anything 
    start = {idx} # start from prev step 
    for i in range(1,rmax+1):
        found = set()
        for idx1 in start:
            for idx2 in match_backtrack(node,text,idx1):
                found.add(idx2)
                if i >= rmin:
                    output.append(idx2)
        if not found:
            break
        start = found 

    yield from reversed(output)



def re_match(node,text):
    for idx in match_backtrack(node,text,0):
        if idx==len(text):
            return True 
    return False


def regex_backtrack_match(pattern,text):
    node = re_parse(pattern)
    return re_match(node,text)
        