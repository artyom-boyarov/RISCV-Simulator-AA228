#include "BranchResolution.h"
#include <cstdlib>

static void check(bool condition) {
  if (!condition) std::abort();
}

int main() {
  BranchResolution resolution;
  BranchResolutionFault fault{};
  fault.location = FaultLocation::BRANCH_RESOLUTION;
  fault.rate = 1.0;
  for (auto type : {FaultType::STUCK_AT_0, FaultType::STUCK_AT_1, FaultType::BIT_FLIP}) {
    fault.type = type;
    resolution.enableFaults(fault);
    check(resolution.resolve(false) == (type != FaultType::STUCK_AT_0));
    check(resolution.resolve(true) == (type == FaultType::STUCK_AT_1));
    resolution.disableFaults();
    check(!resolution.resolve(false));
    check(resolution.resolve(true));
  }
  fault.type = FaultType::BIT_FLIP;
  fault.rate = 0.5;
  resolution.enableFaults(fault);
  int flips = 0;
  for (int i = 0; i < 10000; ++i) flips += resolution.resolve(false);
  check(flips > 4500 && flips < 5500);
}
