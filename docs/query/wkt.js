// Minimal GeoSPARQL WKT -> GeoJSON geometry parser.
//
// A geo:wktLiteral may start with a CRS IRI, e.g.
//   "<http://www.opengis.net/def/crs/EPSG/0/4674> POLYGON ((-19.62 -43.89, ...))"
// Without the IRI the CRS is OGC CRS84 (longitude latitude). With an EPSG
// geographic CRS such as 4674 (SIRGAS 2000) or 4326 (WGS 84) the axis order is
// latitude longitude, so the coordinates are swapped. GeoJSON is always [lon, lat].
// Supports POINT, LINESTRING, POLYGON, MULTI*, GEOMETRYCOLLECTION, EMPTY, Z/M.

// EPSG geographic 2D/3D CRSs (latitude first) likely to appear in Brazilian data.
const LAT_LON_EPSG = new Set([4326, 4674, 4618, 4225, 4989, 4979, 4258, 4269, 4171, 4283, 4612]);

export function crsIsLatLon(crsIri) {
    const m = /EPSG\/\d+\/(\d+)\s*$/.exec(crsIri);
    return m ? LAT_LON_EPSG.has(Number(m[1])) : false;
}

export function parseWkt(literal) {
    let text = String(literal).trim();
    let swap = false;
    const crs = /^<([^>]*)>\s*/.exec(text);
    if (crs) {
        text = text.slice(crs[0].length);
        swap = crsIsLatLon(crs[1]);
    }
    const tokens = text.match(/[A-Za-z]+|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|[(),]/g) || [];
    let i = 0;
    const peek = () => tokens[i];
    const next = () => tokens[i++];
    const expect = (t) => {
        const got = next();
        if (got !== t) throw new Error(`WKT: expected "${t}" but found "${got}"`);
    };
    const isNumber = (t) => t !== undefined && /^[-+.\d]/.test(t);
    const more = () => (peek() === "," ? (next(), true) : false);

    function coord() {
        const nums = [];
        while (isNumber(peek())) nums.push(parseFloat(next()));
        if (nums.length < 2) throw new Error("WKT: coordinate with fewer than two numbers");
        return swap ? [nums[1], nums[0]] : [nums[0], nums[1]];
    }
    function coords() { // ( x y, x y ) ; also accepts MULTIPOINT ((x y), (x y))
        expect("(");
        const out = [];
        do {
            if (peek() === "(") { next(); out.push(coord()); expect(")"); }
            else out.push(coord());
        } while (more());
        expect(")");
        return out;
    }
    function rings() {
        expect("(");
        const out = [];
        do out.push(coords()); while (more());
        expect(")");
        return out;
    }
    function geometry() {
        const type = String(next()).toUpperCase();
        while (/^(Z|M|ZM)$/i.test(peek() || "")) next();
        if (/^EMPTY$/i.test(peek() || "")) { next(); return null; }
        switch (type) {
            case "POINT": { expect("("); const c = coord(); expect(")"); return { type: "Point", coordinates: c }; }
            case "LINESTRING": return { type: "LineString", coordinates: coords() };
            case "POLYGON": return { type: "Polygon", coordinates: rings() };
            case "MULTIPOINT": return { type: "MultiPoint", coordinates: coords() };
            case "MULTILINESTRING": return { type: "MultiLineString", coordinates: rings() };
            case "MULTIPOLYGON": {
                expect("(");
                const polys = [];
                do polys.push(rings()); while (more());
                expect(")");
                return { type: "MultiPolygon", coordinates: polys };
            }
            case "GEOMETRYCOLLECTION": {
                expect("(");
                const geoms = [];
                do { const g = geometry(); if (g) geoms.push(g); } while (more());
                expect(")");
                return { type: "GeometryCollection", geometries: geoms };
            }
            default:
                throw new Error(`WKT: unsupported geometry type "${type}"`);
        }
    }
    return geometry();
}
