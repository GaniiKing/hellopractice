def findFloor( arr, x):
        # code here
        smaller = []
        largest = arr[0]
        outs = []
        for i in range(len(arr)):
            if arr[i] <= x:
                smaller.append(arr[i])
        
        for num in smaller:
            if num > largest:
                largest = num
        
        for i in range(len(arr)):
            if largest == arr[i]:
                outs.append(i)
        
        if len(outs)>=1:
            return outs[-1]
        else:
            return -1
                

print(findFloor([1,2,8,10,10,12,19],0))