import random
from datetime import date

import streamlit as st 


TELLERS = [
    "Teller A",
    "Teller B",
    "Teller C",
    "Teller D",
    "Teller E",
    "Teller F",
    "Teller G",
    "Teller H",
]

POSITION_SLOTS = [
    "galbar",
    "galsel",
    "galtim",
    "sumpang",
    "cepat",
    "induk",
    "induk",
    "mpp",
]

TELLER_D_FORBIDDEN = {"galbar", "mpp", "galtim"}


def generate_schedule():
    rng = random.SystemRandom()

    schedule = []
    remaining_tellers = TELLERS.copy()
    remaining_slots = POSITION_SLOTS.copy()

    teller_d_allowed_slots = [
        slot for slot in remaining_slots
        if slot not in TELLER_D_FORBIDDEN
    ]

    teller_d_position = rng.choice(teller_d_allowed_slots)

    schedule.append({
        "Teller": "Teller D",
        "Posisi/Loket": teller_d_position,
    })

    remaining_tellers.remove("Teller D")
    remaining_slots.remove(teller_d_position)

    rng.shuffle(remaining_tellers)
    rng.shuffle(remaining_slots)

    for teller, position in zip(remaining_tellers, remaining_slots):
        schedule.append({
            "Teller": teller,
            "Posisi/Loket": position,
        })

    position_order = {
        "galbar": 1,
        "galsel": 2,
        "galtim": 3,
        "sumpang": 4,
        "cepat": 5,
        "induk": 6,
        "mpp": 7,
    }

    schedule.sort(key=lambda row: position_order[row["Posisi/Loket"]])
    return schedule


def validate_schedule(schedule):
    position_counts = {}

    for row in schedule:
        position = row["Posisi/Loket"]
        position_counts[position] = position_counts.get(position, 0) + 1

        if row["Teller"] == "Teller D" and position in TELLER_D_FORBIDDEN:
            return False, "Teller D ditempatkan pada posisi yang dilarang."

    required_counts = {
        "galbar": 1,
        "galsel": 1,
        "galtim": 1,
        "sumpang": 1,
        "cepat": 1,
        "induk": 2,
        "mpp": 1,
    }

    if position_counts != required_counts:
        return False, "Jumlah teller per posisi tidak sesuai aturan."

    assigned_tellers = [row["Teller"] for row in schedule]
    if sorted(assigned_tellers) != sorted(TELLERS):
        return False, "Ada teller yang duplikat atau belum terjadwal."

    return True, "Jadwal valid."


st.set_page_config(
    page_title="DSS Rotasi Teller",
    page_icon="📋",
    layout="centered",
)

st.title("Sistem Pendukung Keputusan Rotasi Teller")
st.caption("Generator jadwal harian Teller Instansi")

st.write(f"Tanggal jadwal: **{date.today().strftime('%d-%m-%Y')}**")

with st.expander("Aturan Penjadwalan", expanded=False):
    st.markdown(
        """
        - Total teller: 8 orang.
        - Total posisi/loket: 7 posisi.
        - Posisi `induk` membutuhkan tepat 2 teller.
        - Posisi lainnya masing-masing membutuhkan tepat 1 teller.
        - Teller D tidak boleh ditempatkan di `galbar`, `mpp`, dan `galtim`.
        """
    )

if "schedule" not in st.session_state:
    st.session_state.schedule = generate_schedule()

if st.button("Generate Jadwal", type="primary", use_container_width=True):
    st.session_state.schedule = generate_schedule()

schedule = st.session_state.schedule
is_valid, validation_message = validate_schedule(schedule)

st.subheader("Hasil Jadwal Rotasi")

st.dataframe(
    schedule,
    use_container_width=True,
    hide_index=True,
)

if is_valid:
    st.success(validation_message)
else:
    st.error(validation_message)

st.subheader("Ringkasan Posisi")

summary = {}
for row in schedule:
    position = row["Posisi/Loket"]
    summary.setdefault(position, []).append(row["Teller"])

summary_rows = [
    {
        "Posisi/Loket": position,
        "Teller Bertugas": ", ".join(tellers),
    }
    for position, tellers in summary.items()
]

st.dataframe(
    summary_rows,
    use_container_width=True,
    hide_index=True,
)
