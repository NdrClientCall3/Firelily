import bpy,sys
p=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=p,load_ui=False,use_scripts=False)
D=bpy.data
def val(s):
    v=getattr(s,'default_value',None)
    try: return '('+','.join('%.3g'%x for x in v)+')'
    except TypeError: return '%.4g'%v if isinstance(v,float) else str(v)
def dump(t,nm):
    print('\n######',nm)
    for n in t.nodes:
        if n.bl_idname in('NodeReroute','NodeFrame'): continue
        ex=''
        for a in('operation','blend_type','data_type','interpolation_type','vector_type','convert_from','convert_to','layer_name','uv_map','attribute_name'):
            if hasattr(n,a): ex+=f' {a}={getattr(n,a)}'
        if hasattr(n,'node_tree') and n.node_tree: ex+=' GROUP='+n.node_tree.name
        if hasattr(n,'image') and n.image: ex+=' IMG='+n.image.name
        if hasattr(n,'color_ramp'): ex+=' RAMP '+n.color_ramp.interpolation+' '+'; '.join('%.3f:(%s)'%(e.position,','.join('%.3g'%c for c in e.color)) for e in n.color_ramp.elements)
        ins=[]
        for s in n.inputs:
            if not s.enabled: continue
            if s.is_linked:
                l=s.links[0]; f,fs=l.from_node,l.from_socket
                while f.bl_idname=='NodeReroute' and f.inputs[0].is_linked:
                    l=f.inputs[0].links[0]; f,fs=l.from_node,l.from_socket
                ins.append(f'{s.name}<-[{f.name}].{fs.name}')
            elif hasattr(s,'default_value'): ins.append(f'{s.name}={val(s)}')
        print(f' [{n.name}] {n.bl_idname.replace("ShaderNode","")}{ex}{" muted" if n.mute else ""} | '+' ; '.join(ins))
for g in D.node_groups: dump(g,'GROUP '+g.name)
for m in D.materials:
    if m.node_tree and not m.name.startswith('mmd_tools') : 
        if m.name.startswith('mmd_edge') and m.name not in('mmd_edge.面','mmd_edge.髮','mmd_edge.衣','mmd_edge.disabled'): continue
        dump(m.node_tree,f'MAT {m.name} blend={m.blend_method} cull={m.use_backface_culling}')
dump(D.scenes[0].node_tree,'COMPOSITOR')
o=D.objects['宵宫_mesh']
print('\nMODIFIERS')
for m in o.modifiers:
    print(m.name,m.type,{k.identifier:(getattr(m,k.identifier).name if hasattr(getattr(m,k.identifier),'name') else getattr(m,k.identifier)) for k in m.bl_rna.properties if not k.is_readonly and k.identifier not in('name','show_in_editmode','show_on_cage')})
print('VG',[g.name for g in o.vertex_groups if 'edge' in g.name.lower() or 'mmd' in g.name.lower()])
import collections
c=collections.Counter(); q=collections.Counter()
for f in o.data.polygons: c[o.data.materials[f.material_index].name]+=1; q[len(f.vertices)]+=1
print(c,q); print('dims',o.dimensions[:])
e=D.scenes[0].eevee
print({k:getattr(e,k) for k in('use_shadows','taa_render_samples') if hasattr(e,k)}, D.scenes[0].view_settings.exposure,D.scenes[0].view_settings.gamma)
for l in D.objects:
    if l.type=='LIGHT':print(l.name,l.data.type,l.data.energy,l.data.color[:],l.rotation_euler[:],[c.type for c in l.constraints])
