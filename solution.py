import json

class FitnessTracking:
    def __init__(self):
        self.users = {}
        self.workouts = {}
        self.workoutCount = 1
        self.personalRecord = {}
        self.goals = {}
        self.goalCount = 1
    
    def registerUser(self,timestamp,userId,name)->bool:
        if userId in self.users:
            return False
        self.users[userId] = {
            'timestamp':timestamp,
            'name':name
        }
        return True
    
    def logWorkout(self,timestamp,userId,workoutType,durationMinutes,metrics:dict)-> str:
        if userId not in self.users:
            return ""
        workoutId = f"workout_{self.workoutCount}"
        self.workoutCount += 1
        self.workouts[workoutId] = {
            'timestamp':timestamp,
            'userId':userId,
            'workoutType':workoutType,
            'durationMinutes':durationMinutes,
            'metrics':metrics
        }
        for metric, value in metrics.items():
            key = (userId, workoutType, metric)
            if key not in self.personalRecord or value > self.personalRecord[key]:
                self.personalRecord[key] = value
        
        return workoutId
    
    def getWorkout(self,timestamp,workoutId)->str:
        if workoutId not in self.workouts:
            return None
        return json.dumps(self.workouts[workoutId])
    
    def deleteWorkout(self,timestamp,workoutId,userId)->bool:
        if workoutId not in self.workouts or userId not in self.users:
            return False
        workout = self.workouts[workoutId]
        if workout['userId'] != userId:
            return False
        del self.workouts[workoutId]
        return True
    
    def getPersonalRecord(self,timestamp,userId,workType,metric)->float|None:
        if (userId,workType,metric) not in self.personalRecord:
            return None
        return self.personalRecord[(userId,workType,metric)]
    
    def getRecentWorkouts(self,timestamp,userId,limit)->list[str]:
        if userId not in self.users:
            return []
        workouts = [(wId,info['timestamp']) for wId,info in self.workouts.items() if info['userId']==userId]
        workouts = sorted(workouts,key=lambda x:-x[1])
        return [val[0] for val in workouts[:limit]]
    
    def getWorkoutsByType(self,timestamp,userId,workoutType,startTime,endTime)->list[str]:
        if userId not in self.users:
            return []
        workouts = [(wId,info['timestamp']) for wId,info in self.workouts.items() if info['userId']==userId and info['workoutType']==workoutType and startTime<=info['timestamp']<endTime]
        workouts = sorted(workouts,key=lambda x:x[1])
        return [val[0] for val in workouts]
    
    def setGoal(self,timestamp,userId,workoutType,metric,targetValue,deadline)->str:
        if userId not in self.users:
            return ""
        goalId = f"goal_{self.goalCount}"
        self.goalCount += 1
        self.goals[goalId] = {
            'createAt':timestamp,
            'record':(userId,workoutType,metric),
            'targetValue':targetValue,
            'deadline':deadline
        }
        return goalId
    
    def checkGoalProgress(self,timestamp,goalId)->str:
        if goalId not in self.goals:
            return ""
        goal = self.goals[goalId]
        time_elapsed = timestamp - goal['createAt']
        total_time = goal['deadline'] - goal['createAt']
        if goal['record'] not in self.personalRecord:
            return ""
        current_best = self.personalRecord[goal['record']]
        on_track = True if (current_best/ goal['targetValue']) >= (time_elapsed/total_time) else False
        return json.dumps({'current_best':current_best,'target':goal['targetValue'],'pct_complete':(current_best/goal['targetValue'])*100,'on_track':on_track})
    
    def getActiveGoals(self,timestamp,userId)->list[str]:
        if userId not in self.users:
            return []
        goals = [(gId,info['deadline']) for gId,info in self.goals.items() if userId in info['record'] and info['deadline']>timestamp]
        goals = sorted(goals,key=lambda x:x[1])
        return [gId for gId, _ in goals]
    
    def getWeeklySummary(self,timestamp,userId)->str:
        if userId not in self.users:
            return ""
        startTime = timestamp - 604800
        endTime = timestamp
        totalWorkouts, totalCalories = 0,0
        workoutTypes = {}
        for info in self.workouts.values():
            if info['userId']==userId and startTime < info['timestamp']+info['durationMinutes'] and endTime > info['timestamp']:
                totalWorkouts += 1
                totalCalories += info['metrics'].get('calories',0)
                if info['workoutType'] not in workoutTypes:
                    workoutTypes[info['workoutType']] = 0
                workoutTypes[info['workoutType']] += 1
        if len(workoutTypes) == 0:
            return ""
        workoutTypes = sorted(workoutTypes.items(),key=lambda x:-x[1])
        mostActiveType = workoutTypes[0][0]
        return json.dumps({'totalWorkouts':totalWorkouts,'totalCalories':totalCalories,'mostActiveType':mostActiveType})
    
    def getStreak(self,timestamp,userId)->int:
        if userId not in self.users:
            return 0
        count = 0
        day_end = (timestamp //86400+1) * 86400
        for i in range(30):
            start = day_end - 86400
            end = day_end
            exists = any(
                info['userId']==userId and start<=info['timestamp']<end
                for info in self.workouts.values())
            if not exists:
                break
            count += 1
            day_end = start
        return count
    
    def getLeaderboard(self,timestamp,n,startTime,endTime)->list[str]:
        userCount = {}
        for uId,info in self.users.items():
            workouts = sum(1 for wId,details in self.workouts.items() if details['userId']==uId and startTime < details['timestamp']+details['durationMinutes'] and endTime > details['timestamp'])
            userCount[uId]=workouts
        userCounts = sorted(userCount.items(),key=lambda x:-x[1])
        return [f"{uid}({count})" for uid, count in userCounts[:n]]
    


if __name__ == "__main__":
    ft = FitnessTracking()
    assert(ft.registerUser(1,"user1","name1"))==True
    assert(ft.registerUser(1,"user1","name1"))==False
    assert(ft.registerUser(1,"user2","name2"))==True

    assert(ft.logWorkout(1,"user1","type1",100,{'distance_km':10,'calories':200}))=="workout_1"
    assert(ft.logWorkout(2,"user1","type2",80,{'distance_km':8,'calories':180}))=="workout_2"
    assert(ft.logWorkout(3,"user2","type3",70,{'distance_km':7,'calories':170}))=="workout_3"
    assert(ft.logWorkout(3,"user2","type4",60,{'distance_km':6,'calories':160}))=="workout_4"

    print(ft.getWorkout(3,"workout_1"))

    assert(ft.deleteWorkout(3,"workout_4","user2"))==True

    print("\n ----- stage 2 -----")

    assert(ft.getPersonalRecord(3,"user1","type1","distance_km")) == 10
    print(ft.getRecentWorkouts(3,"user1",4))
    print(ft.getWorkoutsByType(3,"user1","type1",1,4))

    print("\n ----- stage 3 -----")
    assert(ft.setGoal(4,"user1","type1","distance_km",12,90000)) == "goal_1"
    assert(ft.setGoal(4,"user2","type2","calories",280,80000)) == "goal_2"
    print(ft.checkGoalProgress(4,"goal_1"))
    print(ft.getActiveGoals(4,"user1"))

    print("\n ----- stage 4 -----")
    print(ft.getWeeklySummary(100000,"user1"))
    print(ft.getStreak(100000,"user1"))
    print(ft.getLeaderboard(100000,4,1,100000))






        
    


        
    
