#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 3__.py
@Author     : LeeCQ
@Date-Time  : 2019/12/4 15:58

"""
<<<<<<< HEAD
import abc


class Ford:
    def __init__(self):
        self.type = 'ford'

    def car_run(self):
        print('%s is running' % self.type)

    def car_turn(self):
        print('%s is turning' % self.type)

    def car_stop(self):
        print('%s is stopping' % self.type)


class Buick:
    def __init__(self):
        self.type = 'buick'

    def car_run(self):
        print('%s is running' % self.type)

    def car_turn(self):
        print('%s is turning' % self.type)

    def car_stop(self):
        print('%s is stopping' % self.type)


class Cadillac:
    def __init__(self):
        self.type = 'cadillac'

    def car_run(self):
        print('%s is running' % self.type)

    def car_turn(self):
        print('%s is turning' % self.type)

    def car_stop(self):
        print('%s is stopping' % self.type)


class AutoSystem(object):

    def __init__(self, car):
        self.car = car

    def car_run(self):
        self.car.car_run()

    def car_turn(self):
        self.car.car_turn()

    def car_stop(self):
        self.car.car_stop()


if __name__ == '__main__':
    ford = Ford()
    buick = Buick()
    cadillac = Cadillac()
    autosystem = AutoSystem(ford)
    autosystem.car_run()
    autosystem.car_turn()
    autosystem.car_stop()
    autosystem.car = buick
    print('*' * 100)
    autosystem.car_run()
    autosystem.car_turn()
    autosystem.car_stop()
    print("*" * 100)
    autosystem.car = cadillac
    autosystem.car_run()
    autosystem.car_turn()
    autosystem.car_stop()
=======
>>>>>>> 0f663d9cdbaca672411c54e3f484639a12f0b328
