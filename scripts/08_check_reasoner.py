"""Run HermiT (the reasoner shipped with Protégé) on the ontologies and the examples.

In:  ontology/edgv-hidrografia.owl, ontology/wbmg.owl, ontology/wbmg-examples.owl
     (written by 07_protege_files.py)
     data/processed/waterbodies_mg.ttl (classes the converter asserted, to compare)

Checks
1. The two ontologies plus the examples are consistent, with no unsatisfiable class.
2. Classification: the examples carry only the ET-EDGV facts (tipoMassaDagua, parts),
   and HermiT must infer the same wbo classes that 04_to_rdf.py asserts in the data.
3. Reservoirs are artificial (wbo:Reservoir ⊑ artificial value true): proved by check 5,
   because owlready2 does not write inferred data property values back.
4. Version mapping: a synthetic ET-EDGV 2.1.3 Trecho_Massa_Dagua of type Rio is
   classified as a 3.0 Massa_Dagua and a wbo:WideRiverStretch.
5. Negative test: a reservoir recorded as not artificial makes the ontology inconsistent.

HermiT needs Java; by default the JRE inside the Protégé folder is used.
Set the JAVA_EXE environment variable to use another one.
"""
import os
import shutil
import sys

import owlready2 as o
from rdflib import Graph, URIRef
from rdflib.namespace import RDF

import config

# Java for HermiT: $JAVA_EXE, else java on PATH, else the JRE that ships with Protégé on the author's machine.
o.JAVA_EXE = (os.environ.get("JAVA_EXE") or shutil.which("java")
              or r"C:\Users\felip\Protege\Protege-5.6.9\jre\bin\java.exe")
if not os.path.exists(o.JAVA_EXE):
    sys.exit("Java not found: set JAVA_EXE to a java executable (HermiT needs it).")
WBO_NS = str(config.WBO)
EDGV_NS = str(config.EDGV)

# wbo classes the reasoner should infer (the converter asserts them in the data)
CHECKED = ["WaterBody", "StandingWaterBody", "Lake", "Reservoir", "WideRiverStretch",
           "AbandonedMeander", "Lagoon", "Bay", "Inlet", "Ocean", "OtherWaterBody",
           "River", "LakeFeature", "ReservoirFeature"]


def load_world():
    """Load the three ontologies from the local files, resolving the w3id imports."""
    world = o.World()
    base = "file://" + str(config.ONTOLOGY).replace("\\", "/") + "/"
    edgv = world.get_ontology(base + "edgv-hidrografia.owl").load()
    world.ontologies["https://w3id.org/fair-bc250-mg/edgv"] = edgv
    wbmg = world.get_ontology(base + "wbmg.owl").load()
    world.ontologies["https://w3id.org/fair-bc250-mg/ontology"] = wbmg
    examples = world.get_ontology(base + "wbmg-examples.owl").load()
    return world, examples


def reason(world, examples):
    with examples:
        o.sync_reasoner_hermit(world, infer_property_values=True, debug=0)


def types_of(ind):
    names = {c.iri for c in ind.INDIRECT_is_a if hasattr(c, "iri")}
    return {n[len(WBO_NS):] for n in names if n.startswith(WBO_NS) and n[len(WBO_NS):] in CHECKED}


def main():
    ok = True
    world, examples = load_world()
    individuals = list(examples.individuals())
    print(f"loaded: {len(list(world.classes()))} classes, {len(individuals)} individuals")

    # 1. consistency
    try:
        reason(world, examples)
        print("[PASS] consistent")
    except o.OwlReadyInconsistentOntologyError as e:
        print("[FAIL] inconsistent:", e)
        sys.exit(1)
    unsat = list(world.inconsistent_classes())
    ok &= not unsat
    print(f"[{'PASS' if not unsat else 'FAIL'}] unsatisfiable classes: {unsat or 'none'}")

    # 2. classification against what the converter asserted
    data = Graph().parse(config.PROCESSED / "waterbodies_mg.ttl")
    print("\nclassification (inferred by HermiT vs asserted by 04_to_rdf.py):")
    for ind in sorted(individuals, key=lambda i: i.iri):
        node = URIRef(ind.iri)
        if (node, None, None) not in data:
            continue
        asserted = {str(t)[len(WBO_NS):] for t in data.objects(node, RDF.type)
                    if str(t).startswith(WBO_NS) and str(t)[len(WBO_NS):] in CHECKED}
        if not asserted and not ind.iri.startswith(str(config.WF)):
            continue  # drainage lines and geometries: nothing to classify
        inferred = types_of(ind)
        same = inferred == asserted
        ok &= same
        label = ind.label.first() if ind.label else ind.name
        # owlready2 writes back inferred object property values only, so artificial = true
        # is not shown here; check 5 proves the entailment (false -> inconsistent).
        extra = "  (artificial = true entailed, see check 5)" if "Reservoir" in inferred else ""
        print(f"  [{'ok' if same else 'DIFF'}] {ind.iri.rsplit('/', 2)[-2]}/{ind.name:<8} {label:<32} "
              f"{', '.join(sorted(inferred)) or '-'}{'' if same else '   asserted: ' + ', '.join(sorted(asserted))}{extra}")

    # 4. version mapping
    legacy = world["https://w3id.org/fair-bc250-mg/ontology/examples#Legacy213RiverStretch"]
    inferred = {c.iri for c in legacy.INDIRECT_is_a if hasattr(c, "iri")}
    good = EDGV_NS + "Massa_Dagua" in inferred and WBO_NS + "WideRiverStretch" in inferred
    ok &= good
    print(f"\n[{'PASS' if good else 'FAIL'}] ET-EDGV 2.1.3 Trecho_Massa_Dagua (tipo Rio) -> "
          f"{', '.join(sorted(i.rsplit('/', 1)[-1].rsplit('#', 1)[-1] for i in inferred if i.startswith((WBO_NS, EDGV_NS))))}")

    # 5. negative test in a fresh world
    world2, examples2 = load_world()
    with examples2:
        bad = world2[EDGV_NS + "Massa_Dagua"]("NotArtificialReservoir")
        bad.tipoMassaDagua = world2[EDGV_NS + "Tipo_Massa_Dagua/RepresaAcude"]
        bad.artificial = False
    try:
        reason(world2, examples2)
        print("[FAIL] reservoir with artificial = false was accepted")
        ok = False
    except o.OwlReadyInconsistentOntologyError:
        print("[PASS] reservoir with artificial = false is inconsistent, as intended")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
