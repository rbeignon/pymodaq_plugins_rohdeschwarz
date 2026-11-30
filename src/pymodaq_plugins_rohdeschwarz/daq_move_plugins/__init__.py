import importlib
from pathlib import Path
<<<<<<< HEAD
from .. import set_logger

=======
from pymodaq.daq_utils.daq_utils import set_logger
>>>>>>> 8b7b54d04dd939ab18334089278df4ad330f9376
logger = set_logger('move_plugins', add_to_console=False)

for path in Path(__file__).parent.iterdir():
    try:
        if '__init__' not in str(path):
            importlib.import_module('.' + path.stem, __package__)
    except Exception as e:
        logger.warning("{:} plugin couldn't be loaded due to some missing packages or errors: {:}".format(path.stem, str(e)))
        pass

