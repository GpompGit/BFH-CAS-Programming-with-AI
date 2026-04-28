#function_heat_manual.py
# Calculates the temperature profile of a mass flow of water for a given Power
#Represent a plot of temperature vs time for a given mass flow rate and power input


def heat(mass_flow_rate, power_input, initial_temperature, final_temperature):
    # mass flow rate in kg/s, power input in kW, temperatures in Celsius
    specific_heat_capacity = 4.186 # J/Kg K for water
    delta_temperature = final_temperature - initial_temperature
    time = (mass_flow_rate * specific_heat_capacity * delta_temperature) / power_input /1000
    heat_added = mass_flow_rate * specific_heat_capacity * delta_temperature
    print(f"Heat added to the water: {heat_added / 1000} KJ")
    print(f"Time required to heat the water: {time} seconds")
    return

# call the function in terminal as  python -i function_heat_manual.py
# then heat(10, 15, 10, 90)

