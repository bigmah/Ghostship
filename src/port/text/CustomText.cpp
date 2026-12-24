#include "CustomText.h"

#include <cstring>
#include <map>
#include <string>
#include <vector>

#include <spdlog/spdlog.h>

#include "port/Engine.h"
#include "game/save_file.h"

extern "C" {
#include "sm64.h"
#include "course_table.h"
#include "dialog_ids.h"
#include "game/ingame_menu.h"
}

namespace {

struct Glyph {
    const char* text;
    uint8_t code;
};

// Multi-character tokens first. Codes are from charmap.txt.
constexpr Glyph kGlyphs[] = {
    { "[A]", 0x54 }, { "[B]", 0x55 }, { "[C]", 0x56 }, { "[Z]", 0x57 }, { "[R]", 0x58 },
    { "[%]", 0xE0 }, // number passed with the dialog (stars missing, race time...)
    { "\n", 0xFE },  { " ", 0x9E },   { "'", 0x3E },   { ".", 0x3F },   { ",", 0x6F },   { "-", 0x9F },
    { "/", 0xD0 },   { "(", 0xE1 },   { ")", 0xE3 },   { "+", 0xE4 },   { "&", 0xE5 },   { ":", 0xE6 },
    { "!", 0xF2 },   { "%", 0xF3 },   { "?", 0xF4 },   { "~", 0xF7 },   { "$", 0xF9 },   { "*", 0xFA },
    { "^", 0x50 },   { "|", 0x51 },   { "<", 0x52 },   { ">", 0x53 },
};

std::vector<uint8_t> Encode(const char* text) {
    std::vector<uint8_t> out;
    bool quoteOpen = false;
    for (const char* p = text; *p != '\0';) {
        const char c = *p;
        if (c >= '0' && c <= '9') {
            out.push_back(c - '0');
        } else if (c >= 'A' && c <= 'Z') {
            out.push_back(c - 'A' + 0x0A);
        } else if (c >= 'a' && c <= 'z') {
            out.push_back(c - 'a' + 0x24);
        } else if (c == '"') {
            out.push_back(quoteOpen ? 0xF6 : 0xF5);
            quoteOpen = !quoteOpen;
        } else {
            const Glyph* found = nullptr;
            for (const Glyph& glyph : kGlyphs) {
                if (std::strncmp(p, glyph.text, std::strlen(glyph.text)) == 0) {
                    found = &glyph;
                    break;
                }
            }
            if (found == nullptr) {
                SPDLOG_ERROR("CustomText: no glyph for byte 0x{:02X} in \"{}\"", (uint8_t) c, text);
                out.push_back(0x9E);
                p++;
                continue;
            }
            out.push_back(found->code);
            p += std::strlen(found->text);
            continue;
        }
        p++;
    }
    out.push_back(0xFF);
    return out;
}

struct CourseText {
    const char* name; // "16 NAME": number, space, NAME. The menus skip the first 3 characters.
    const char* acts[6];
};

struct DialogText {
    int id;
    int8_t linesPerBox; // 1-6
    int16_t leftOffset; // 30 left, 95 centre, 150 right
    const char* text;
};

// Each course keeps its names in <course>.inc.h as COURSE(...) and its dialogs as DIALOG(...) lines.
// Course and act names: capitals, digits and ' . , - & ! ? only.
#define COURSE(name, act1, act2, act3, act4, act5, act6) { name, { act1, act2, act3, act4, act5, act6 } },
#define DIALOG(id, linesPerBox, leftOffset, text)
constexpr CourseText kCourses[] = { // in COURSE_ order, starting at the course after COURSE_RR
#include "tbt.inc.h"
#include "wmh.inc.h"
#include "sss.inc.h"
#include "mnc.inc.h"
#include "slo.inc.h"
};
#undef COURSE
#undef DIALOG
static_assert(sizeof(kCourses) / sizeof(kCourses[0]) == COURSE_STAGES_MAX - COURSE_RR,
              "one COURSE per course after COURSE_RR");

#define COURSE(name, act1, act2, act3, act4, act5, act6)
#define DIALOG(id, linesPerBox, leftOffset, text) { id, linesPerBox, leftOffset, text },
constexpr DialogText kDialogs[] = {
#include "castle.inc.h"
#include "tbt.inc.h"
#include "wmh.inc.h"
#include "sss.inc.h"
#include "mnc.inc.h"
#include "slo.inc.h"
};
#undef COURSE
#undef DIALOG

} // namespace

uint8_t* CustomText::CourseName(uint32_t courseIndex) {
    static std::map<uint32_t, std::vector<uint8_t>> cache;
    if (courseIndex < COURSE_RR || courseIndex >= COURSE_STAGES_MAX) {
        return nullptr;
    }
    auto [it, inserted] = cache.try_emplace(courseIndex);
    if (inserted) {
        it->second = Encode(kCourses[courseIndex - COURSE_RR].name);
    }
    return it->second.data();
}

uint8_t* CustomText::ActName(uint32_t courseIndex, uint32_t actIndex) {
    static std::map<uint32_t, std::vector<uint8_t>> cache;
    if (courseIndex < COURSE_RR || courseIndex >= COURSE_STAGES_MAX || actIndex >= 6) {
        return nullptr;
    }
    auto [it, inserted] = cache.try_emplace(courseIndex * 6 + actIndex);
    if (inserted) {
        it->second = Encode(kCourses[courseIndex - COURSE_RR].acts[actIndex]);
    }
    return it->second.data();
}

DialogEntry* CustomText::Dialog(uint32_t dialogId) {
    struct Stored {
        std::vector<uint8_t> text;
        DialogEntry entry;
    };
    static std::map<uint32_t, Stored> cache;
    if (auto it = cache.find(dialogId); it != cache.end()) {
        return &it->second.entry;
    }
    for (const DialogText& dialog : kDialogs) {
        if ((uint32_t) dialog.id == dialogId) {
            Stored& stored = cache[dialogId]; // map nodes never move, so the pointers stay valid
            stored.text = Encode(dialog.text);
            stored.entry.unused = 1;
            stored.entry.linesPerBox = dialog.linesPerBox;
            stored.entry.leftOffset = dialog.leftOffset;
            stored.entry.width = 200;
            stored.entry.str = stored.text.data();
            return &stored.entry;
        }
    }
    return nullptr;
}
