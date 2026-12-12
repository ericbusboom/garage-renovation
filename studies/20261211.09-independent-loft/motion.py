"""Check the packed display meshes at converged relative displacements."""
from scipy.spatial.transform import Rotation
from loft import *
from loft_fit import build,straight_shoe,trimesh


def motion(g,objs,runs):
    assert len(runs)==8
    for post,datum in g['guides'].items():
        base,fork,axle,block,race=[objs[k] for k in datum['parts']]
        x,y=211.5,g['nodes'][datum['base_node']]['y']
        center=np.array([x,y,PIN])
        first,plain,_=straight_shoe(x,y)
        # The inner race never projects beyond its circumsphere. The
        # nearest face of the socket must lie outside that radius.
        ball=race.to_mesh64()
        radius=np.linalg.norm(ball.vert_properties[:,:3]-center,axis=1).max()
        socket=block.to_mesh64()
        faces=socket.vert_properties[socket.tri_verts,:3]
        near=trimesh.triangles.closest_point(faces,np.tile(center,(len(faces),1)))
        clearance=np.linalg.norm(near-center,axis=1).min()-radius
        assert clearance>0,clearance
        data=g['joint_review']['guide_fit'][post]
        previous=[]
        worst=0
        tilts=[]
        for tag,r in runs.items():
            for lc,row in r['contact'].items():
                q=row[post]
                a,b,c=q['turn_fe_rad']
                mat=Rotation.from_rotvec([a,-c,b]).as_matrix()
                tilts.append(np.linalg.norm([a,b,c]))
                lift=np.clip(q['opening_in'],0,TRAVEL)
                delta=np.array([0.,0.,lift])
                def move(solid):
                    return solid.transform(np.c_[mat,center+delta-mat@center])
                hit=(first^move(plain)).volume()
                if hit>.001:previous.append([tag,lc,round(hit,6)])
                slide=block.translate(delta)
                for obj in (move(fork),move(axle)):
                    worst=max(worst,(base^obj).volume(),(slide^obj).volume())
                assert worst<.001,(tag,lc,post,worst)
        assert len(tilts)==544
        data.update(orientations=len(tilts),old_fork_hits=previous,
                    max_relative_rotation_deg=round(float(np.rad2deg(max(tilts))),4),
                    mesh_radial_clearance_in=round(float(clearance),6),
                    peak_overlap_in3=round(worst,6))
        print(post,len(tilts),'positions',len(previous),'straight fork hits, revised max',worst,'gap',clearance,'tilt',max(tilts))


if __name__=='__main__':
    folder=Path(sys.argv[1])
    g,mesh,view,page,changed,objs,old=build()
    motion(g,objs,{tag:json.loads((folder/f'guide-{tag}.json').read_text()) for tag in CASES['guide']})
