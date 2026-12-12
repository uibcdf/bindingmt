// Isolation of the atom-only CPU route for an offline numerical comparison.
// No Pose reader is linked. Any use of Rosetta's object-model route fails.
#pragma once
#include <core/types.hh>
#include <cassert>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

namespace utility {
using std::to_string;
namespace io { using izstream = std::ifstream; }
namespace excn {
class Exception : public std::runtime_error {
public:
    Exception(char const*, int, std::string const& s) : std::runtime_error(s) {}
    void add_msg(std::string const& s) { std::runtime_error::operator=(std::runtime_error(s)); }
};
}
}
#define CREATE_EXCEPTION(T, ...) T(__FILE__, __LINE__, __VA_ARGS__)
#define runtime_assert(x) do { if (!(x)) throw std::runtime_error(#x); } while (0)
#include <numeric/xyzVector.hh>

namespace basic {
struct Sink : std::ostream {
    Sink() : std::ostream(nullptr) {}
    bool visible() const { return false; }
};
struct Tracer {
    Sink Debug, Trace;
    std::ostream& Error = std::cerr;
    explicit Tracer(char const*) {}
};
namespace gpu { struct Timer { explicit Timer(std::ostream&) {} }; }
namespace database {
inline bool open(std::ifstream &input, char const* name) {
    input.open(name);
    return input.good();
}
}
}

namespace ObjexxFCL {
struct FArray1D_bool {
    FArray1D_bool(core::Size, bool) { std::abort(); }
    bool operator()(core::Size) const { std::abort(); }
};
}
namespace core {
namespace conformation {
class Residue {
public:
    Residue const &type() const { std::abort(); }
    Residue const &atom_type(Size) const { std::abort(); }
    std::string name() const { std::abort(); }
    std::string name3() const { std::abort(); }
    std::string atom_name(Size) const { std::abort(); }
    bool is_metal() const { std::abort(); }
    bool is_virtual(Size) const { std::abort(); }
    bool is_acceptor() const { std::abort(); }
    bool is_donor() const { std::abort(); }
    Size nheavyatoms() const { std::abort(); }
    Size seqpos() const { std::abort(); }
    Real lj_radius() const { std::abort(); }
    numeric::xyzVector<Real> xyz(Size) const { std::abort(); }
};
}
namespace pose {
class Pose {
public:
    Size num_jump() const { std::abort(); }
    Size size() const { std::abort(); }
    Pose const &fold_tree() const { std::abort(); }
    void partition_by_jump(Size, ObjexxFCL::FArray1D_bool&) const { std::abort(); }
    conformation::Residue const &residue(Size) const { std::abort(); }
};
}
}
