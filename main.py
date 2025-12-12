# ----------------------------------------------------------------------------------------------------------------------
# Imports
import numpy as np
import matplotlib.pyplot as plt

# ----------------------------------------------------------------------------------------------------------------------
# Global Variables
# This is used as a more lenient zero since arithmetic with non-terminating numbers sometimes give results
# that should be zero but are actually 1E-15 for example.
tolerance = 1e-9

# Source: https://www.fredericton.ca/resident-services/parking/electric-vehicle-charging-stations
# How much does it cost to charge?
# Charging your EV at a City of Fredericton Level 2 charging station (7.2 kW) costs $1.50 per hour,pro-rated per minute.
# Assuming that the ev pulls the full 7.2 kw the whole time, then price per kWh = 1.50/7.2 =0.2083 $/kwh
EVChargingPrice = 0.21  # in $/kWh | rounded up to 0.21 for simplicity

# Source: https://nbeub.ca/index.php?page=current-petroleum-prices-2
dieselPrice = 1.795  # in $/litre

hoursInADay = 24


# ----------------------------------------------------------------------------------------------------------------------
# Classes

# This class is used to define an electric vehicle with V2L capabilities
class EV:
    def __init__(self, make, model, capacity, currentSOC, minSOC, dischargeRate, arrivalTime, departureTime):
        self.make = make
        self.model = model
        self.capacity = capacity  # in kWh
        self.currentSOC = currentSOC  # in %
        self.minSoc = minSOC  # in %
        self.maxSOC = 100
        self.dischargeRate = dischargeRate  # in Kw
        self.currentCharge = (self.currentSOC / self.maxSOC) * self.capacity  # in kWh
        self.minCharge = (self.minSoc / self.maxSOC) * self.capacity  # in kWh
        self.arrivalTime = arrivalTime  # (0-23)
        self.departureTime = departureTime  # (0-23)
        self.validState = True

    # this changes the variable valid state to indicate whether a given EV is done with charging for the day.
    def signalDoneCharging(self):
        self.validState = False
    #This method takes in the current time and returns true if the EV is available at that time and is in a
    #valid state. False otherwise
    def isAvailable(self, currentTime):
        validTime = (currentTime >= self.arrivalTime) and (currentTime < self.departureTime)
        validState = self.validState
        return validState and validTime
    # This method takes in how much to discharge and will update the relevent variables: current charge and curent SOC
    # accordingly
    def decrementSocByDischarge(self, dischargedKWH):
        self.currentCharge -= dischargedKWH
        self.currentSOC = self.currentCharge / self.capacity * 100
        if self.currentSOC < self.minSoc:
            raise SystemExit("Took too much power from your EV Owner, Not COOL!")
    #Simple toString method
    def __str__(self):
        return f"{self.make} {self.model} | Current SOC: {self.currentSOC}"

# This class is used to define a diesel generator
class DieselGenerator:
    def __init__(self, maxPower, fuelConsumption):
        self.maxPower = maxPower  # in kW
        self.fuelConsumption = fuelConsumption  # in liters per hour per usage bracket
        self.fuelConsumed = 0
    # This method takes in the amount of power drawn and the current time and updates its total fuel consumption and
    # also records the diesel load and remaining load
    def generate(self, powerDraw, currentHour):
        self.updateFuelConsumption(powerDraw)
        dieselLoad[currentHour] = powerDraw
        remainingLoad[currentHour] = remainingLoad[currentHour] - dieselLoad[currentHour]
    # this method takes in the power draw and updates the amount of fuel consumed for the generator
    # by first determining which usage category the power draw falls in.
    def updateFuelConsumption(self, powerDraw):
        percentUsage = powerDraw / self.maxPower
        if percentUsage <= 0.25:
            self.fuelConsumed += self.fuelConsumption[0.25]
        elif percentUsage <= 0.50:
            self.fuelConsumed += self.fuelConsumption[0.50]
        elif percentUsage <= 0.75:
            self.fuelConsumed += self.fuelConsumption[0.75]
        elif percentUsage <= 1.00:
            self.fuelConsumed += self.fuelConsumption[1.00]
        else:
            raise SystemExit("Error: Power draw exceeds rated max power of specified generator (Generator go KABOOM!)")


# ----------------------------------------------------------------------------------------------------------------------
# Configuration variables

# 0 for ev only, 1 for ev and diesel, 2 for diesel only
scenario = 2

comfortCenterLoad = 200

# source for the capacity and discharge rates: https://ev-database.org/
EV1 = EV("Hyundai", "Kona Electric", 65.4, 80, 20, 3.6, 8, 18)
EV2 = EV("Hyundai", "IONIQ 5", 60.0, 85, 20, 3.6, 9, 17)
EV3 = EV("Kia", "EV6", 74.0, 70, 25, 3.6, 10, 16)
EV4 = EV("Ford", "F-150 Lightning", 131.0, 90, 15, 9.6, 6, 22)
EV5 = EV("Mitsubishi", "Outlander PHEV", 20.0, 75, 30, 1.5, 12, 20)
EV6 = EV("Chevrolet", "Silverado EV", 200.0, 95, 20, 10.2, 7, 23)
EVFleet = np.array([EV1, EV2, EV3, EV4, EV5, EV6])


"""
This fleet is able to manage the entire load by itself

EV1 = EV("Hyundai", "Kona Electric",      65.4, 80, 20, 3.6,  6, 18)
EV2 = EV("Hyundai", "IONIQ 5",            60.0, 85, 20, 3.6,  8, 20)
EV3 = EV("Kia",     "EV6",                74.0, 70, 25, 3.6, 10, 22)
EV4 = EV("Ford",    "F-150 Lightning",   131.0, 90, 15, 9.6,  0, 24)
EV5 = EV("Mitsubishi", "Outlander PHEV",  20.0, 75, 30, 1.5, 12, 24)
EV6 = EV("Chevrolet", "Silverado EV",    200.0, 95, 20, 10.2, 0, 24)
EVFleet = np.array([EV1, EV2, EV3, EV4, EV5, EV6])
"""
# Source: https://www.cummins.com/generators/c50d6
gen1 = DieselGenerator(34, {0.25: 3, 0.50: 6, 0.75: 8, 1.00: 10})

# ----------------------------------------------------------------------------------------------------------------------
# Setup Variables

hourlyCCLoad = np.full(hoursInADay, comfortCenterLoad / hoursInADay)
remainingLoad = np.copy(hourlyCCLoad)
hours = np.arange(hoursInADay)
dieselLoad = np.zeros(hoursInADay)
evLoad = np.zeros(hoursInADay)


# ----------------------------------------------------------------------------------------------------------------------
# Helper Methods

# This method calculates the cost of diesel fuel given how much fuel has been consumed
def calculateDieselFuelCost(fuelConsumed): return fuelConsumed * dieselPrice

# This method calculates the cost of electricity given how much electricity has been consumed
def calculatePowerCost(powerDischarged): return powerDischarged * EVChargingPrice


# This method leverages the isAvaiable method to return a list of available EVs at a given time.
def getAvailableEVs(EVFleet, currentTime):
    availableEVList = []
    for x in EVFleet:
        if x.isAvailable(currentTime):
            availableEVList.append(x)
    return np.array(availableEVList)


# ----------------------------------------------------------------------------------------------------------------------
# Main Code - Simulation Loop

for h in hours:
    if scenario == 0 or scenario == 1:  # the same first step with the EVs will happen in either scenario
        availableEVs = getAvailableEVs(EVFleet, h)
        n = availableEVs.size
        if n > 0:
            splitKWH = remainingLoad[h] / n
            discharged = {ev: 0.0 for ev in EVFleet}
            done = False
            while not done:
                progressMade = False
                for x in availableEVs:

                    remaining_contribution = x.dischargeRate - discharged[x]
                    if remaining_contribution <= tolerance: continue

                    can_provide = 0
                    max_contribution = x.dischargeRate
                    potential_contribution = x.currentCharge - splitKWH

                    if potential_contribution >= x.minCharge and splitKWH <= max_contribution:
                        can_provide = splitKWH
                    elif potential_contribution >= x.minCharge and splitKWH > max_contribution:
                        can_provide = max_contribution
                    elif potential_contribution < x.minCharge and splitKWH > max_contribution:
                        can_provide = min(max_contribution, x.currentCharge - x.minCharge)
                        x.signalDoneCharging()
                    else:
                        can_provide = x.currentCharge - x.minCharge
                        x.signalDoneCharging()

                    can_provide = min(can_provide, remaining_contribution)
                    if can_provide <= tolerance: continue

                    x.decrementSocByDischarge(can_provide)
                    discharged[x] += can_provide
                    remainingLoad[h] -= can_provide
                    evLoad[h] += can_provide
                    progressMade = True

                if not progressMade: break

                if remainingLoad[h] > tolerance:
                    availableEVs = getAvailableEVs(EVFleet, h)
                    if availableEVs.size == 0:
                        done = True
                    else:
                        n = availableEVs.size
                        splitKWH = remainingLoad[h] / n
                else:
                    remainingLoad[h] = 0
                    done = True

        if scenario == 1 and remainingLoad[h] > tolerance:
            powerDraw = min(remainingLoad[h], gen1.maxPower)
            gen1.generate(powerDraw, h)
    elif scenario == 2:
        powerDraw = min(remainingLoad[h], gen1.maxPower)
        gen1.generate(powerDraw, h)
    else:
        raise SystemExit("Invalid scenario selected")

# ----------------------------------------------------------------------------------------------------------------------
# Main Code - Result Analysis

dieselCost = calculateDieselFuelCost(gen1.fuelConsumed)
powerCost = calculatePowerCost(evLoad.sum())

print("Diesel Fuel Price: $", f"{dieselCost:.2f}")
print("Discharged Power Price: $", f"{powerCost:.2f}")
print("Total Cost: $", f"{(dieselCost + powerCost):.2f}")
print("\n")
print("EV Load: ", evLoad.sum())
print("\n")
print("Diesel Load: ", dieselLoad)
print("\n")
print("Remaining Load: ", remainingLoad)

# Baseload graph
plt.figure()
plt.plot(hours, hourlyCCLoad, label='Comfort Center Load (kW)', color='black', linestyle='-', marker='o')
plt.legend()
plt.xlabel("Hour of the Day")
plt.ylabel("Power (kW)")
plt.title(f'Baseload for Average Size Comfort Center ({comfortCenterLoad}kWh/day')
plt.grid(True)

# Scenario zero graph (ev only)
if scenario == 0:
    plt.figure()
    plt.plot(hours, evLoad, label='EV Supply (kW)', color='green', linestyle='-', marker='o')
    plt.plot(hours, remainingLoad, label='Remaining Load (kW)', color='red', linestyle='--', marker='o')
    plt.xlabel("Hour of the Day")
    plt.ylabel("Power (kW)")
    plt.legend()
    plt.title("Scenario 0 - EV only")
    plt.grid(True)
# Scenario 1 graph (ev + diesel)
elif scenario == 1:
    plt.figure()
    plt.plot(hours, evLoad, label='EV Supply (kW)', color='green', linestyle='-', marker='o')
    plt.plot(hours, dieselLoad, label='Diesel Supply (kW)', color='orange', linestyle='-', marker='o')
    plt.plot(hours, remainingLoad, label='Remaining Load (kW)', color='red', linestyle='--', marker='o')
    plt.xlabel("Hour of the Day")
    plt.ylabel("Power (kW)")
    plt.legend()
    plt.title("Scenario 1 - EV and Diesel")
    plt.grid(True)
# Scenario 2 graph (diesel only)
elif scenario == 2:
    plt.figure()
    plt.plot(hours, dieselLoad, label='Diesel Supply (kW)', color='orange', linestyle='-', marker='o')
    plt.plot(hours, remainingLoad, label='Remaining Load (kW)', color='red', linestyle='--', marker='o')
    plt.xlabel("Hour of the Day")
    plt.ylabel("Power (kW)")
    plt.legend()
    plt.title("Scenario 2 - Diesel Only")
    plt.grid(True)

plt.show()
