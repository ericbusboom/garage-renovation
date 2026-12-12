"""Human-readable findings and engineer handoff, from signed case data."""
from handoff import *
from html import escape
from math import hypot

def show():
    bases=json.loads((OUT/'bearings.json').read_text())
    g=json.loads((OUT/'geometry.json').read_text())
    rev=g['joint_review']
    primary=list(PRIMARY.values())
    deployed=RUNS['deployed-20-review']
    adverse=RUNS['deployed-20-reduced']
    w=bases['W4.base']
    wp=bases['West post.base']
    peak=max((m['dcr'],k) for r in primary for k,m in r['members'].items())
    maxs=lambda k,n: max(r['span'][k][n] for r in primary)
    spanrows=''
    for n in ('B-1A','B-2','B-1','BWI south','BWI north'):
        L=maxs(n,'span_in')
        live=max(r['live_span'][n]['sag_in'] for r in primary)
        spanrows+=f'<tr><th>{n}</th><td>{L:.2f}</td><td>{abs(maxs(n,"sag_in")):.3f} / {L/240:.3f}</td><td>{abs(live):.3f} / {L/360:.3f}</td><td>{maxs(n,"absolute_down_in"):.3f}</td></tr>'
    baserows=''
    for n,b in sorted(bases.items(),key=lambda it:-it[1]['up']):
        f=b['at_min_up'] if b['up'] else b['at_max_down']
        baserows+=f'<tr><th>{b["label"]}</th><td>{b["up"]:,.0f}</td><td>{b["down"]:,.0f}</td><td>{b["shear"]:,.0f}</td><td>{f[5]:,.0f}</td><td>{f[1]}</td></tr>'
    notes={'minimal':'No east brace or splice','plain':'Splice only','splice':'Brace and splice','review':'Recommended · brace only',
           'low':'Weaker panels','bare':'No new panel stiffness','partial':'Softer post head','lift':'Include static lift with earthquake',
           'reduced':'Higher seismic force · R = 2','fine':'Finer brace mesh'}
    trialrows=''
    for k,label in notes.items():
        r=RUNS['deployed-20-'+k]
        trialrows+=f'<tr class="{k}"><th>{label}</th><td>{maximum(r,0)[0]:.3f}</td><td>{maximum(r,2)[0]:.3f}</td><td>{r["reactions"]["W4.base"]["max_uplift"]:,.0f}</td><td>{r["reactions"]["EF@-63.base"]["max_uplift"]:,.0f}</td><td>{max(t["dcr"] for t in r["members"].values()):.3f}</td></tr>'
    f=w['at_min_up']
    web=json.loads((HERE/'usgs-screen.json').read_text())['request']['url']
    html=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Garage | Structural review</title>
<style>
*{{box-sizing:border-box}}body{{background:#f5f6f4;color:#163349;font:16px/1.5 system-ui;margin:0}}main{{margin:auto;max-width:1020px;padding:26px 20px 60px}}nav,.row{{display:flex;align-items:center;gap:15px;flex-wrap:wrap}}nav{{justify-content:space-between;font-weight:650}}h1{{font-size:clamp(30px,5vw,45px);letter-spacing:-.035em;line-height:1.08;margin:28px 0 8px}}h2{{line-height:1.25;letter-spacing:-.02em;font-size:23px;margin:0 0 14px}}p{{max-width:86ch}}a{{color:#075987;text-underline-offset:3px}}article{{background:white;border:1px solid #dbe0de;padding:22px;border-radius:12px;margin:18px 0}}.warn{{padding:15px 18px;border-left:4px solid #c04c24;background:#ffede0}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}}td,th{{white-space:nowrap;text-align:right;padding:9px;border-bottom:1px solid #dce2e6}}th:first-child{{text-align:left}}thead{{color:#476077;background:#f0f4f7}}.review{{background:#d6f3eb}}.reduced{{background:#fff1db}}.button{{background:#103e58;text-decoration:none;padding:9px 15px;color:#fff;border-radius:7px}}small{{color:#4e626d}}li{{margin:8px 0}}svg{{width:100%;display:block;min-width:540px}}@media print{{article{{break-inside:avoid}}body{{background:white;font-size:10pt}}td,th{{font-size:9pt;padding:4px}}nav{{display:none}}}}
</style><main><nav><span>GARAGE &nbsp; / &nbsp; 11 DECEMBER 2026 &nbsp; / &nbsp; STUDY 06</span><a class="button" href="garage-3d.html">Open whole garage ↗</a></nav>
<h1>Keep the post and continuous beams</h1>
<p>Use one post at B-2, keep BWI unbroken through both loft crossings and run BE in one piece. Add the short east diagonal. All column positions, beam lines, openings, equipment and exterior dimensions stay in place.</p>
<p class="warn"><b>Engineering review required before construction.</b> The northwest corner has {w['up']:,.0f} lb of modeled uplift with {f[5]:,.0f} lb of simultaneous horizontal force. Soil, anchors, panel fastening, connection strength and the purchased roof remain unverified.</p>
<article><h2>What changes on the east side</h2>
<div class="scroll"><svg viewBox="0 0 740 218" role="img" aria-label="East shed wall before and after with continuous BE and a diagonal from E-S3 base up to E-S2">
<rect x="1" y="1" width="359" height="215" rx="8" fill="#f0f4f7"/><rect x="380" y="1" width="359" height="215" rx="8" fill="#eef5f1"/>
<g font-size="15" font-weight="650" fill="#193e56"><text x="20" y="26">Accepted · east elevation</text><text x="400" y="26">Revision · same supports</text></g>
<g stroke="#73899a" stroke-width="8"><path d="M50 64V182 M120 64V182 M430 64V182 M500 64V182"/></g>
<path stroke="#276398" stroke-width="10" d="M45 60H330M425 60H710"/><path stroke="#bd502f" stroke-width="7" d="M430 65L500 179"/>
<g fill="#173950" font-size="14"><text x="34" y="204">E-S2</text><text x="105" y="204">E-S3</text><text x="413" y="204">E-S2</text><text x="485" y="204">E-S3</text>
<text x="165" y="50">BE · continues north →</text><text x="545" y="50">BE · no splice →</text><text x="144" y="123">Open frame bay</text><text x="535" y="122">Added diagonal</text><text x="535" y="144">inside shed wall</text></g>
<path stroke="#bd502f" d="M463 119H529"/><path stroke="#788e96" stroke-width="2" d="M20 183H335 M400 183H715"/></svg></div>
<p>Omitting the splice removes a field joint and improves the upper-level movement check. The tradeoff is more uplift at E-S2. Removing the diagonal would save roughly 70 lb of tube but increase W4 uplift in the matched run. Price the foundations together with steel and erection.</p>
<div class="row"><a href="garage-3d.html#east">East wall</a><a href="garage-3d.html#j97">Post head</a><a href="garage-3d.html#j78">B-1A</a><a href="garage-3d.html#floor">Loft</a><a href="garage-3d.html#w4">W4 corner</a><a href="garage-3d.html#bases">All foundations</a></div></article>
<article><h2>Loft sag under gravity</h2>
<p>Both span screens are met in all four main runs. A simple bearing at B-2 left the model unstable in an earlier test. The revised cap, positive roll restraint and paired web ribs need a designed force path. A post alone does not establish that restraint.</p>
<div class="scroll"><table><thead><tr><th>Span</th><th>Length</th><th>Total sag / L÷240</th><th>Live sag / L÷360</th><th>Absolute drop</th></tr></thead>{spanrows}</table></div>
<p><small>Inches. Peak downward deflection relative to moving supports versus total movement from the unloaded position. Includes 100 psf floor load and the applicable static lift. Check vibration, settlement, slip, upward deflection, local bearing and long-term wood behavior separately.</small></p>
<p>Both sides of B-1A and B-2 terminate at the BWI web. Gold plates, holes, bolts, stiffeners, seats and cuts are fit concepts. Verify forces at the actual faces, eccentricity, rotation, torsion, local buckling, bolts, welds and access.</p></article>
<article><h2>Where the force goes</h2>
<p>For the post below B-2 allow for an engineered concrete foundation. The main runs put as much as {wp['down']:,.0f} lb downward there. The screen gives the slab no anchorage credit. At W4, W3 and N1 the priority is resisting uplift through the posts, foundations and soil. Check tied footings in both directions.</p>
<div class="scroll"><table><thead><tr><th>Base</th><th>Uplift</th><th>Compression</th><th>Max shear</th><th>Concurrent shear</th><th>Vertical case</th></tr></thead>{baserows}</table></div>
<p><small>Pounds, four main runs. Concurrent shear is paired with peak uplift, or compression where there is no uplift. Use signed simultaneous vectors in <a href="base-actions.csv">base actions</a> for individual checks. The maximum columns occur independently.</small></p></article>
<article><h2>How much the assumptions matter</h2>
<p>Crane deployed, upper deck input 20 kip/in. The first four rows use the same diaphragm assumptions. Remaining rows change one feature of the recommended framing. Horizontal movements are unamplified point differences in the earthquake combinations. They exclude foundation flexibility.</p>
<div class="scroll"><table><thead><tr><th>Check</th><th>Loft, in</th><th>Upper, in</th><th>W4 up, lb</th><th>E-S2 up, lb</th><th>Peak ratio</th></tr></thead>{trialrows}</table></div>
<p>Across both crane states and deck assumptions the largest main member demand/capacity ratio is {peak[0]:.3f} at {peak[1]}. With R reduced from 3.25 to 2, west brace BR-W-2 reaches {adverse['members']['BR-W-2']['dcr']:.3f} and the trial northwest roof chord reaches {adverse['members']['Hip NW bottom chord 01']['dcr']:.3f}. Neither reduction factor is established for this structure. No code drift, stability or joint approval follows from these ratios.</p>
<p>The <a href="https://www.sandiego.gov/sites/default/files/2026-04/dsd_25_building_code_local_ammendments.pdf#page=1">City of San Diego notice</a> and <a href="https://www.dgs.ca.gov/BSC/Resources/2025-Title-24-California-Code-Changes/2025-Part-2-Chapter-35-Referenced-Standards">California referenced standards</a> inform the permit review. The <a href="{escape(web)}">USGS screening point</a> uses default soil and Risk Category II. The inherited checks still use earlier standards. Confirm jurisdiction, governing code, actual site conditions, wind exposure, mass, irregularity, lateral system and amplification.</p></article>
<article><h2>Open before fabrication</h2><ol>
<li><b>Field survey.</b> Verify the <a href="garage-3d.html#wall">wall openings</a>, footing depths, edges, utilities and slab. Resolve <a href="garage-3d.html#clash">glazing, shelf, crate and walkway overlaps</a> before ordering steel.</li>
<li><b>Load transfer.</b> Engineer floor and sloped roof panels, boundary members, collectors and fasteners. Verify effective lengths at B-SO, R-W1 and five solar rafters. Check base plates or embedment, concrete breakout, sliding and settlement.</li>
<li><b>Supplier drawings.</b> Obtain a finished roof system, reconcile bearing forces, <a href="garage-3d.html#solar">transitions</a> and {len(rev['other_intersections_in3'])} <a href="garage-3d.html#roof">trial roof intersections</a>. Confirm crane guides, impacts, fatigue and rated loads with its designer.</li>
<li><b>Final analysis.</b> A licensed structural engineer should update the frame with actual stiffnesses, details and load combinations, check erection stability and prepare the permit calculations and drawings.</li></ol>
<p>The packed geometry check cleared {rev['resolved']} overlap pairs and verified {len(rev['contacts'])} intended contacts to 0.001 in. The 236 remaining structural overlap pairs are in or touch the trial roof. Solid walls and glazing are reported separately. Twenty-four non-solid crane display items were excluded from this volume test.</p>
<div class="row"><a href="members.csv">Members</a><a href="stations.csv">Station checks</a><a href="joint-actions.csv">Joint forces</a><a href="panel-actions.csv">Panel springs</a><a href="base-actions.csv">Bases</a><a href="fit.csv">Fit register</a><a href="geometry.json">Geometry</a><a href="README.md">Methods</a></div></article></main></html>"""
    (OUT/'results.html').write_text(html+'\n')


if __name__=='__main__':
    show()
