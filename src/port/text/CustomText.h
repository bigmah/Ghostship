#pragma once
// Text for the added courses, written in plain ASCII and encoded into the SM64 dialog charset on first use.
// Every getter returns nullptr for an id this file does not define; the caller then uses the archives.
#include <cstdint>

struct DialogEntry;

namespace CustomText {
uint8_t* CourseName(uint32_t courseIndex); // COURSE_x - 1
uint8_t* ActName(uint32_t courseIndex, uint32_t actIndex); // COURSE_x - 1, 0..5
DialogEntry* Dialog(uint32_t dialogId);
} // namespace CustomText
