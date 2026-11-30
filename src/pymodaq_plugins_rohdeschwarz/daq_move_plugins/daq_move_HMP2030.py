from pymodaq.control_modules.move_utility_classes import DAQ_Move_base, comon_parameters_fun, main, DataActuatorType, \
    DataActuator  # common set of parameters for all actuators
from pymodaq.utils.daq_utils import ThreadCommand  # object used to send info back to the main thread
from pymodaq.utils.parameter import Parameter
from pymodaq_plugins_rohdeschwarz.hardware.HMP2030 import HMP2030, get_ports
import numpy as np
from pymodaq_utils import logger

# from pymeasure import HMP4040

class DAQ_Move_HMP2030(DAQ_Move_base):
    """ Instrument plugin class for an actuator.
    
    Controls HMP2030 Power Supply. It has been tested for PyMoDAQ 5.3 on Windows 11. You need to install the driver HO720

    Attributes:
    -----------
    controller: object
        The particular object that allow the communication with the hardware, in general a python wrapper around the
         hardware library.
    """
    _controller_units = 'V'
    is_multiaxes = True
    axes_names = [1, 2, 3]
    _epsilon = 0.01
    ports_list = list(get_ports())
    data_actuator_type = DataActuatorType.DataActuator

    params = [{'title': 'Address:', 'name': 'address', 'type': 'list',
               'value':ports_list[0], 'limits':ports_list, 'readonly': False},
              ] + comon_parameters_fun(is_multiaxes, axes_names, epsilon=_epsilon)

    def ini_attributes(self):
        #  autocompletion
        self.controller: HMP2030 = None
        pass

    def get_actuator_value(self):
        """Get the current value from the hardware with scaling conversion.

        Returns
        -------
        float: The position obtained after scaling conversion.
        """
        pos = DataActuator(title=self._title, data=self.controller.get_control_value("VOLT"), units=self.axis_unit)  # when writing your own plugin replace this line
        pos = self.get_position_with_scaling(pos)
        return pos

    def close(self):
        """Terminate the communication protocol"""

        self.controller.close_communication()  # when writing your own plugin replace this line

    def commit_settings(self, param: Parameter):
        """Apply the consequences of a change of value in the detector settings

        Parameters
        ----------
        param: Parameter
            A given parameter (within detector_settings) whose value has been changed by the user
        """
        if param.name() == "address":
            self.controller.set_address(param.value())

    def ini_stage(self, controller=None):
        """Actuator communication initialization

        Parameters
        ----------
        controller: (object)
            custom object of a PyMoDAQ plugin (Slave case). None if only one actuator by controller (Master case)

        Returns
        -------
        info: str
        initialized: bool
            False if initialization failed otherwise True
        """

        self.controller = self.ini_stage_init(old_controller=controller,
                                              new_controller=HMP2030())
        info = "Initializing HMP2030"
        initialized = self.controller.open_communication(
            address=self.settings.child("address").value())
        if initialized:
            self.settings.child("address").setValue(
                self.controller.get_address())

        return info, initialized

    def move_abs(self, value):
        """ Move the actuator to the absolute target defined by value

        Parameters
        ----------
        value: (float) value of the absolute target positioning
        """
        llvalue = self.check_bound(value)  # if user checked bounds, the defined bounds are applied here
        self.target_value = llvalue
        value = self.set_position_with_scaling(value)  # apply scaling if the user specified one
        in_range = self.controller.set_control_value(value.value(), channel=self.axis_value,
                                                    ctrparam="VOLT")
        if not in_range:
            self.stop_motion()

        self.controller._set_on(channel=self.axis_value)

    def move_rel(self, value: DataActuator):
        """ Move the actuator to the relative target actuator value defined by value

        Parameters
        ----------
        value: (float) value of the relative target positioning
        """
        value = self.check_bound(self.current_position + value) - self.current_position
        self.target_value = value + self.current_position
        value = self.set_position_relative_with_scaling(value)

        ## TODO for your custom plugin
        raise NotImplemented  # when writing your own plugin remove this line
        self.controller.your_method_to_set_a_relative_value(value)  # when writing your own plugin replace this line
        self.emit_status(ThreadCommand('Update_Status', ['Some info you want to log']))

    def move_home(self):
        """Call the reference method of the controller"""

        ## TODO for your custom plugin
        raise NotImplemented  # when writing your own plugin remove this line
        self.controller.your_method_to_get_to_a_known_reference()  # when writing your own plugin replace this line
        self.emit_status(ThreadCommand('Update_Status', ['Some info you want to log']))

    def stop_motion(self):
        """Stop the actuator and emits move_done signal"""

        self.controller._set_off(self.axis_value)


if __name__ == '__main__':
    main(__file__)
