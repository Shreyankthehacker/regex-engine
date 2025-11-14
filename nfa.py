# start --> door_in --> subgraph --> door_out --> end
#              ^                         |
#              |                         |
#              +-------------------------+

# this door in is for the start of the repition (like {3,6}) the subgraph is the part that has to be repeated 


# id2node is the mapping from nteger id to the graph nodes


from parser import REPEAT_LIMIT,re_parse

def make_nfa(node,start,end,id2node):
    if node is None:
        start.append((None,end))
    elif node == 'dot':
        start.append(('dot',end))
    elif isinstance(node,str):
        start.append((node,end))
    elif node[0]=='cat':
        middle = []
        id2node[id(middle)] = middle
        make_nfa(node[1],start,middle,id2node)
        make_nfa(node[2],middle,end,id2node)
    elif node[0]=='split':
        make_nfa(node[1],start,end,id2node)
        make_nfa(node[2],start,end,id2node)
    elif node[0]=='repeat':
        make_nfa_repeat(node,start,end,id2node)
    else :
        assert not "Reachable"



def make_nfa_repeat(node,start,end,id2node):
    _,node,rmin,rmax = node
    rmax = min(rmax,REPEAT_LIMIT)

    door_in = []

    door_out = ('boss',door_in,end,rmin,rmax)
    id2node[id(door_in)] = door_in
    id2node[id(door_out)] = door_out

    make_nfa(node,door_in,door_out,id2node)

    start.append((None,door_in))
    if rmin==0:
        start.append((None,end))


def re_full_match_nfa(node,text):
    start ,end = [],[]
    id2node = {id(start):start,id(end):end}
    make_nfa(node,start,end,id2node)

    node_set = {(id(start),())}
    nfa_expand(node_set,id2node)

    for ch in text:
        node_set = nfa_step(node_set,ch,id2node)
        nfa_expand(node_set,id2node)
    return (id(end),()) in node_set

# The nfa_step consumes an input character and finds the next possible position set.
# The nfa_expand traverses free links.


def nfa_step(node_set,ch,id2node):
    assert len(ch)==1
    next_node = set()
    for node,kv in node_set:
        node = id2node[node]
        # only normal nodes
        assert not isinstance(node,tuple),'unexpected boss'
        for cond,dst in node:
            if cond=='dot' or cond==ch:
                next_node.add((id(dst),kv))
    return next_node


def nfa_expand(node_set,id2node):
    start = list(node_set)
    while start:
        new_nodes = []
        for node,kv in start:
            node = id2node[node]
            if isinstance(node,tuple) and node[0]=='boss':
                node_set.remove((id(node),kv))
                for dst,kv in nfa_boss(node,kv):
                    new_nodes.append((id(dst),kv))
            else:
                for cond,dst in node:
                    if cond is None:
                        new_nodes.append((id(dst),kv))
        start = []
        for state in new_nodes:
            if state not in node_set:
                node_set.add(state)
                start.append(state)



def nfa_boss(node,kv):
    _,door_in,end,rmin,rmax = node
    key = id(door_in)
    kv,cnt = kv_increase(kv,key)
    if cnt<rmax:
        yield (door_in,kv)
    if rmin<= cnt<=rmax:
        yield (end,kv_delete(kv,key))



def kv_increase(kv, key):
    kv = dict(kv)
    val = kv.get(key, 0) + 1
    kv[key] = val
    return tuple(sorted(kv.items())), val

def kv_delete(kv,key):
    return tuple((k,v) for k,v in kv if k!=key)



def regex_nfa_match(pattern,text):
    node = re_parse(pattern)
    return re_full_match_nfa(node,text)
        

