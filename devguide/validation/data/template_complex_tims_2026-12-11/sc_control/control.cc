// Read the two ordered heavy-atom arrays in angstroms, without pose import.
#include <core/scoring/sc/ShapeComplementarityCalculator.hh>
#include <iomanip>

int main() {
    using namespace core::scoring::sc;
    ShapeComplementarityCalculator calc;
    int density, count;
    if (!(std::cin >> density >> count) || density < 1 || density > 60 ||
        count <= 1 || count > 5000 || !calc.Init()) return 2;
    calc.settings.density = density;
    std::cout << std::setprecision(17);
    std::cout << calc.settings.rp << ' ' << calc.settings.density << ' '
              << calc.settings.band << ' ' << calc.settings.sep << ' '
              << calc.settings.weight << ' ' << calc.settings.binwidth_dist << ' '
              << calc.settings.binwidth_norm << ' ' << calc.settings.use_rosetta_radii
              << '\n';
    int last = 0;
    for (int i = 0; i < count; i++) {
        Atom a;
        int role;
        std::string name, group;
        double x, y, z;
        if (!(std::cin >> role >> a.nresidue >> group >> name >> x >> y >> z) ||
            role < last || role > 1 || group.size() > 3 || name.size() > 3 ||
            !std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z)) return 3;
        last = role;
        std::strcpy(a.residue, group.c_str());
        std::strcpy(a.atom, name.c_str());
        a.x(x);
        a.y(y);
        a.z(z);
        a.radius = 0;
        a.atom_type_radius = 0;
        if (!calc.AddAtom(role, a)) return 4;
        std::cout << a.radius << ' ';
    }
    std::cout << '\n';
    if (!calc.Calc()) {
        std::cout << calc.GetDots(0).size() << ' ' << calc.GetDots(1).size() << '\n';
        return 5;
    }
    auto const& results = calc.GetResults();
    if (!results.valid || results.nAtoms != core::Size(count)) return 6;
    std::cout << results.sc << ' ' << results.area << ' ' << results.distance << '\n';
    for (int i = 0; i < 2; ++i) {
        auto const& side = results.surface[i];
        std::cout << side.nAtoms << ' ' << side.nAllDots << ' ' << side.nTrimmedDots
                  << ' ' << side.s_median << ' ' << side.trimmedArea << ' '
                  << side.d_median << '\n';
    }
}
