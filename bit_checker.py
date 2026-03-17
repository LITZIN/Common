"""
Import libraries
"""
import struct


"""
Test modules
"""
def check_bit():
    print(struct.calcsize('P') * 8)


if __name__ == "__main__":
    # Check python
    check_bit()
