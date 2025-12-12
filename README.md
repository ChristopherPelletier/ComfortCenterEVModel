# ComfortCenterEVModel

This project is a python based simulation that will simulate a fleet of electric vehicles and a diesel generator to power a comfort center.

This model simulates a 24 hour period of time where 3 scenarios are tested to see whether electrical vehicles are a viable repalcement do diesel generators in comfort centers.

The three scenarios are: Scenario 0, 1, 2

Scenario 0: EV only power supply

Scenario 1: EV and Backup diesel generator as a power supply

Scenario 2: diesel Generator only as a power supply.

This project is a monolithic application, meaning that main.py is the only file that is run for this simulation.

Note that this repository does not have any history because i designed this on my computer and only saw the day of in the instructions that it was supposed to be in a repository from the start. 

In order to run the program, I highly recommend using the PyCharm IDE Community edition as this deals with the imported libraries for you. I've found that trying to run this outside of pycharm is a challenge due to libraries not being recognized.

Once in and IDE, you can simply run the main.py script, and it will give some details in the console window and also display the graph with the given scenario which i used in the conference paper. 

To run different simulations, you can change the variables under the "Configuration Variables" section
I realize that this is not optimal but due to intense course load I was unable to develop a GUI in time. 

The configuration variables include:

Scenario: this variable is only valid for the following values: 0, 1, 2. these numbers correspond with the scenarios i described earlier.

6 different EV configurations, these can be changes to try out different combinations. If another EV is added it must also be added
to the EVFleet array in order to work. And vice versa for removing an EV.
The parameters of the EVS can be changed as well.

a diesel generator configuration: this instantiation's parameters can also be changed to try out different combinations.

and finally you can change the ComfortCenterLoad variable to have comfort centers with different daily electricity consumption.


Unfortunately i did not have time to design any unit tests. But if i did, I would have designed unit tests for each of the methods in the classes and each of the helper methods. 
I also would have changed the main code section into testable methods instead of just being a script.


The code itself is documented to explain what each section does.