from .horizon_sources import *
import sys
EXTRAS={"links":"""py-moneyed scalpl bitstring bitarray PyFunctional mathutils pydub colorama seaborn mizani statsmodels pycountry-convert flatdict symengine sqlglot chess polars pygal altair folium geojson geopy geographiclib haversine polyline pyproj pygeohash timezonefinder numexpr mimesis prettytable wcag-contrast-ratio webcolors colour colormath colorspacious hsluv distinctipy tablib datefinder pymdown-extensions holidays isodate dataclasses-json mathparse portion binarytree anytree textstat syllables uniseg distance shortuuid glom plumbum doit rich-argparse""".split()}


def pull(group):
    with concurrent.futures.ThreadPoolExecutor(5)as pool:
        info=dict(pool.map(fetch,[(group,n)for n in sorted(set(EXTRAS[group]))]))
    print(len(info),sum(r.get("bytes",0)for r in info.values()))
    seal(ROOT/group/"sources.json",info)


if __name__=="__main__":pull(sys.argv[1])
