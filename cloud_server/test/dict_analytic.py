import json
dns = '''{"PageNumber": 1, "TotalCount": 9, "PageSize": 20, "RequestId": "F0D223EF-A502-4B91-839B-360BE4036CDB",
       "DomainRecords": {"Record": [
           {"RR": "blog", "Status": "ENABLE", "Value": "39.98.109.160", "Weight": 1, "RecordId": "18676397575597056",
            "Type": "A", "DomainName": "leecq.xyz", "Locked": false, "Line": "default", "TTL": 600},
           {"RR": "*.penetrate", "Status": "ENABLE", "Value": "39.98.109.160", "Weight": 1,
            "RecordId": "18671526298409984", "Type": "A", "DomainName": "leecq.xyz", "Locked": false, "Line": "default",
            "TTL": 600}, {"RR": "penetrate", "Status": "ENABLE", "Value": "39.98.109.160", "Weight": 1,
                          "RecordId": "18671523701156864", "Type": "A", "DomainName": "leecq.xyz", "Locked": false,
                          "Line": "default", "TTL": 600},
           {"RR": "a", "Status": "ENABLE", "Value": "39.98.109.160", "Weight": 1, "RecordId": "18657251214112768",
            "Type": "A", "DomainName": "leecq.xyz", "Locked": false, "Line": "default", "TTL": 600},
           {"RR": "dns", "Status": "ENABLE", "Value": "ozqyxaqm.40101052.qrwlcdn.top", "Weight": 1,
            "RecordId": "18431810088285184", "Type": "CNAME", "DomainName": "leecq.xyz", "Locked": false,
            "Line": "default", "TTL": 600},
           {"RR": "hao123", "Status": "ENABLE", "Value": "free.cdn.yzjia.top", "Weight": 1,
            "RecordId": "18364983456844800", "Type": "CNAME", "DomainName": "leecq.xyz", "Locked": false,
            "Line": "default", "TTL": 600},
           {"RR": "pan", "Status": "ENABLE", "Value": "file-test.woaim.com", "Weight": 1,
            "RecordId": "18216540861382656", "Type": "CNAME", "DomainName": "leecq.xyz", "Locked": false,
            "Line": "default", "TTL": 600},
           {"RR": "www", "Status": "ENABLE", "Value": "ozqyxaqm.40101052.qrwlcdn.top", "Weight": 1,
            "RecordId": "18210385341791232", "Type": "CNAME", "DomainName": "leecq.xyz", "Locked": false,
            "Line": "default", "TTL": 600},
           {"RR": "@", "Status": "ENABLE", "Value": "ozqyxaqm.40101052.qrwlcdn.top", "Weight": 1,
            "RecordId": "18207518687050752", "Type": "CNAME", "DomainName": "leecq.xyz", "Locked": false,
            "Line": "default", "TTL": 600}]}}'''

dns = json.loads(dns)

print(dns.keys())
