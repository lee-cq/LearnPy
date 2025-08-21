#!/usr/bin/python3
# coding: utf8

import sys, os

sys.path.extend([r'D:/code/Py'])

from cloud_server.ali.ali_dns_domain import *


def cui():
    """CUI界面"""
    strLong = 60
    print('*' * strLong)
    print('**' + ' 1. Add Domain Record '.ljust(strLong - 4) + '**')
    print('**' + ' 2. View lookup all of Record with Domain.'.ljust(strLong - 4) + '**')
    print('**' + ' 3. Update a Domain Record with a RecordID. '.ljust(strLong - 4) + '**')
    print('**' + ' 4. Delete a Domain Record with a domain '.ljust(strLong - 4) + '**')
    print('**' + ' 5. View all of the Operation Logs with a Domain. '.ljust(strLong - 4) + '**')
    print('**' + ' 6. Exit. '.ljust(strLong - 4) + '**')
    print('*' * strLong)


def main():
    """程序的入口"""
    client = AliClientAPI()
    cui()
    _your_choose = input("Enter Your Option: ")
    if _your_choose == '1':
        client.add_record()
    elif _your_choose == '2':
        client.demand_all_record()
    elif _your_choose == '3':
        client.update_use_domain()
    elif _your_choose == '4':
        client.del_record_use_RR()
    elif _your_choose == '5':
        print("The content is under construction ...")
    elif _your_choose == '6':
        os._exit(0)
    else:
        print("Your input is wrong...")
    input('Press any key to continue...')


if __name__ == "__main__":
    while True:
        try:
            os.system("title AliDDNS Client")
            main()
        except:
            print("main() have An Fatal Error Occurred.")
