from django.shortcuts import render, redirect
from .models import *
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from datetime import date


# Create your views here.
def home(request):
    return render(request,'home.html')

def index(request):
    return render(request,'index.html')

def user_login(request):
    error=""
    if request.method == "POST":
        u = request.POST['uname']
        p = request.POST['pwd']
        user = authenticate(username=u, password=p)
        if user:
            try:
                user1 =StudentUser.objects.get(user=user)
                if user1.type =="student":
                    login(request,user)
                    error="no"
                else:
                    error="yes"  
            except:
                error="yes" 
        else:
            error="yes"

    d = {'error':error}                       
    return render(request,'user.login.html',d)


def recruiter_login(request):
    error=""
    if request.method == "POST":
        u = request.POST['uname']
        p = request.POST['pwd']
        user = authenticate(username=u, password=p)
        if user:
            try:
                user1 =Recruiter.objects.get(user=user)
                if user1.type =="recruiter" and user1.status!="pending":
                    login(request,user)
                    error="no"
                else:
                    error="not"  
            except:
                error="yes" 
        else:
            error="yes"

    d = {'error':error}                       
    return render(request,'recruiter.login.html',d) 

def recruiter_signup(request):
    error = ""
    if request.method=="POST":
        f = request.POST['fname']
        l = request.POST['lname']
        i = request.FILES['image']
        p = request.POST['pwd']
        e = request.POST['email']
        con = request.POST['contact']
        gen = request.POST['gender']
        company = request.POST['company']
        try:
            user = User.objects.create_user(first_name=f,last_name=l,username=e,password=p)
            Recruiter.objects.create(user=user,mobile=con,image=i,gender=gen,company=company,type="recruiter",status="pending")
            error="no"
            
        except:
            error="yes"
    d = {'error':error}  
    return render(request,'recruiter.signup.html') 


def contact(request):
    return render(request,'contact.html') 


def user_signup(request):
    error = ""
    if request.method == "POST":
        f = request.POST['fname']
        l = request.POST['lname']
        i = request.FILES['image']
        p = request.POST['pwd']
        e = request.POST['email']
        con = request.POST['contact']
        gen = request.POST['gender']
        try:
            user = User.objects.create_user(first_name=f, last_name=l, username=e, password=p)
            StudentUser.objects.create(user=user, mobile=con, image=i, gender=gen, type="student")
            error = "no"
        except Exception as e:
            print("Error:", e)
            error = "yes"
    d = {'error': error}
    return render(request, 'user.signup.html', d)


def user_home(request):
    if not request.user.is_authenticated:
        return redirect('user_login')

    user = request.user

    # make sure logged-in user is a student
    try:
        student = StudentUser.objects.get(user=user)
    except StudentUser.DoesNotExist:
        # not a student → logout or redirect
        logout(request)
        return redirect('user_login')
    error = ""
    if request.method == "POST":
        student.user.first_name = request.POST['fname']
        student.user.last_name = request.POST['lname']
        student.mobile = request.POST['contact']
        student.gender = request.POST['gender']
        try:
            student.user.save()
            student.save()
            error = "no"
        except:
            error = "yes"
        if 'image' in request.FILES:
            student.image = request.FILES['image']
            student.save()
    d = {
        'student': student,
        'error': error
    }
    return render(request, 'user.home.html', d)


def recruiter_home(request):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')
    user = request.user
    recruiter = Recruiter.objects.get(user=user)
    error = ""
    if request.method == "POST":
        f = request.POST['fname']
        l = request.POST['lname']
        con = request.POST['contact']
        gen = request.POST['gender']

        recruiter.user.first_name = f
        recruiter.user.last_name = l
        recruiter.mobile = con
        recruiter.gender = gen
        try:
            recruiter.save()
            recruiter.user.save()
            error = "no"
        except:
            error = "yes"
            
        try:
            i = request.FILES['image']
            recruiter.image = i
            recruiter.save()
            error = "no"
        except:
            pass   

    d = {'recruiter':recruiter,'error':error}
    return render(request,'recruiter.home.html',d)


def user_navigation(request):
    return render(request,'user.navigation.html') 


def Logout(request):
    logout(request)
    return redirect('index')
 

def admin_navigation(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    return render(request,'admin.navigation.html') 


def admin_home(request):
    return render(request, 'admin.home.html')


def admin_login(request):
    error = ""
    if request.method=='POST':
        u = request.POST['uname']
        p = request.POST['pwd']
        user = authenticate(username=u, password=p)
        try:
            if user.is_staff:
                login(request,user)
                error="no"
            else:
                error="yes"
        except:
            error="yes" 
    d= {'error':error}                   
    return render(request,'admin.login.html',d)


def view_users(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = StudentUser.objects.all()
    d = {'data':data}
    return render(request,'view.users.html',d) 


def delete_users(request,pid):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    student = User.objects.get(id=pid)
    student.delete()
    return redirect('view_users')


def recruiter_pending(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.filter(status__iexact='pending')  # case-insensitive
    d = {'data':data}
    return render(request,'recruiter.pending.html',d) 


def change_status(request,pid):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    error=""
    recruiter = Recruiter.objects.get(id=pid)
    if request.method=="POST":
        s = request.POST['status']
        recruiter.status=s
        try:
            recruiter.save()
            error="no"
        except:
            error="yes"    
    d = {'recruiter':recruiter, 'error':error}
    return render(request,'change.status.html',d) 


def recruiter_accepted(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.filter(status='Accept')
    d = {'data':data}
    return render(request,'recruiter.accepted.html',d) 


def recruiter_rejected(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.filter(status__iexact='reject')  # case-insensitive
    d = {'data':data}
    return render(request,'recruiter.rejected.html',d)


def recruiter_all(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    data = Recruiter.objects.all()
    d = {'data':data}
    return render(request,'recruiter.all.html',d) 


def delete_recruiter(request,pid):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    recruiter = User.objects.get(id=pid)
    recruiter.delete()
    return redirect('recruiter_all')


def change_passwordadmin(request):
    if not request.user.is_authenticated:
        return redirect('admin_login')
    error=""
    if request.method=="POST":
        c = request.POST['currentpassword']
        n = request.POST['newpassword']
        try:
            u = User.objects.get(id=request.user.id)
            if u.check_password(c):
                u.set_password(n)
                u.save()
                error="no"  
            else:
                error="not"
        except:
            error="yes"
    d = {'error':error}        
    return render(request,'change.passwordadmin.html',d) 


def change_passworduser(request):
    if not request.user.is_authenticated:
        return redirect('user_login')
    error=""
    if request.method=="POST":
        c = request.POST['currentpassword']
        n = request.POST['newpassword']
        try:
            u = User.objects.get(id=request.user.id)
            if u.check_password(c):
                u.set_password(n)
                u.save()
                error="no"  
            else:
                error="not"
        except:
            error="yes"
    d = {'error':error}        
    return render(request,'change.passwordadmin.html',d) 


def change_passwordrecruiter(request):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')
    error=""
    if request.method=="POST":
        c = request.POST['currentpassword']
        n = request.POST['newpassword']
        try:
            u = User.objects.get(id=request.user.id)
            if u.check_password(c):
                u.set_password(n)
                u.save()
                error="no"  
            else:
                error="not"
        except:
            error="yes"
    d = {'error':error}        
    return render(request,'change.passwordrecruiter.html',d) 


def add_job(request):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')

    error = ""
    user = request.user

    # Check if this user has a Recruiter profile
    try:
        recruiter = Recruiter.objects.get(user=user)
    except Recruiter.DoesNotExist:
        # Redirect or show message if recruiter not found
        return redirect('recruiter_login')

    if request.method == "POST":
        jt = request.POST.get('jobtitle')
        sd = request.POST.get('startdate')
        ed = request.POST.get('enddate')
        sal = request.POST.get('salary')
        exp = request.POST.get('experience')
        loc = request.POST.get('location')
        skills = request.POST.get('skills')
        des = request.POST.get('description')
        l = request.FILES.get('logo')

        try:
            Job.objects.create(
                recruiter=recruiter,
                start_date=sd,
                end_date=ed,
                title=jt,
                salary=sal,
                image=l,
                description=des,
                experience=exp,
                location=loc,
                skills=skills,
                creationdate=date.today()
            )
            error = "no"
        except Exception as e:
            print("Error creating job:", e)
            error = "yes"

    d = {'error': error}
    return render(request, 'add.job.html', d)



def recruiter_navigation(request):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')
    return render(request,'recruiter.navigation.html')


def job_list(request):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')
    user = request.user
    recruiter = Recruiter.objects.get(user=user)
    job = Job.objects.filter(recruiter=recruiter)
    d = {'job':job}
    return render(request,'job.list.html',d)


def edit_jobdetail(request,pid):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')
    error=""
    job = Job.objects.get(id=pid)
    if request.method == "POST":
        jt = request.POST['jobtitle']
        sd = request.POST['startdate']
        ed = request.POST['enddate']
        sal = request.POST['salary']
        exp = request.POST['experience']
        loc = request.POST['location']
        skills = request.POST['skills']
        des = request.POST['description']
        
        job.title = jt
        job.salary = sal
        job.experience = exp
        job.location = loc
        job.skills = skills
        job.description = des
        try:
            job.save()
            error = "no"
        except:
            error = "yes"
        if sd:
            try:
                job.start_date = sd
                job.save()
            except:
                pass
        else:
            pass
        if ed:
            try:
                job,end_date = ed
                job.save()
            except:
                pass
        else: 
            pass                   
    d = {'error': error, 'job' : job}
    return render(request, 'edit.jobdetail.html',d)

def change_companylogo(request,pid):
    if not request.user.is_authenticated:
        return redirect('recruiter_login')
    error=""
    job = Job.objects.get(id=pid)
    if request.method == "POST":
        cl = request.FILES['logo']
        job.image = cl
        try:
            job.save()
            error = "no"
        except:
            error = "yes"
        
    d = {'error': error, 'job' : job}
    return render(request, 'change.companylogo.html',d)

def latest_job(request):
    job = Job.objects.all().order_by('-start_date')
    d = {'job': job}   # ← यहाँ change
    return render(request,'latest.job.html',d)


def user_latestjob(request):
    if not request.user.is_authenticated:
        return redirect('user_login')
    user = request.user
    try:
        student = StudentUser.objects.get(user=user)
    except StudentUser.DoesNotExist:
        return redirect('user_login')
    job = Job.objects.all().order_by('-start_date')
    applied_jobs = Apply.objects.filter(student=student)
    applied_job_ids = [i.job.id for i in applied_jobs]
    d = {
        'job': job,
        'list': applied_job_ids
    }
    return render(request, 'user_latestjob.html', d)


def job_detail(request, pid):
    job = Job.objects.get(id=pid)
    d = {'job': job}    # ← यहाँ change
    return render(request,'job_detail.html',d)


def applyforjob(request, pid):
    if not request.user.is_authenticated:
        return redirect('user_login')

    error = ""
    user = request.user

    try:
        student = StudentUser.objects.get(user=user)
    except StudentUser.DoesNotExist:
        # user student होइन
        logout(request)
        return redirect('user_login')

    job = Job.objects.get(id=pid)
    today = date.today()

    if job.end_date < today:
        error = "close"
    elif job.start_date > today:
        error = "not open"
    else:
        if request.method == "POST":
            r = request.FILES.get('resume')
            if r:
                Apply.objects.create(
                    job=job,
                    student=student,
                    resume=r,
                    applydate=today
                )
                error = "done"

    return render(request, 'applyforjob.html', {'error': error})
