# function_heat_interactive.py
# Asks the user for a water mass flow rate, power input, and initial/final
# temperatures, then reports the energy required and the time it takes.

SPECIFIC_HEAT_CAPACITY = 4186  # J/(kg*K) for water


def heat(mass_flow_rate, power_input, initial_temperature, final_temperature):
    # mass_flow_rate: kg/s
    # power_input:    kW
    # temperatures:   degrees Celsius
    delta_t = final_temperature - initial_temperature
    energy = mass_flow_rate * SPECIFIC_HEAT_CAPACITY * delta_t   # J (per second of flow)
    time = energy / (power_input * 1000)                         # s
    return energy, time


def ask_float(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("  Please enter a number.")


def main():
    print("Water heating calculator")
    print("------------------------")
    mass_flow_rate     = ask_float("Mass flow rate [kg/s]: ")
    power_input        = ask_float("Power input [kW]: ")
    initial_temperature = ask_float("Initial temperature [C]: ")
    final_temperature  = ask_float("Final temperature [C]: ")

    energy, time = heat(mass_flow_rate, power_input,
                        initial_temperature, final_temperature)

    print()
    print(f"Energy required: {energy / 1000:.2f} kJ")
    print(f"Time required:   {time:.2f} s")


if __name__ == "__main__":
    main()
