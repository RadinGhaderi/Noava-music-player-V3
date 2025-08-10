from customtkinter import *
from CTkListbox import *
from PIL import Image
import music_tag
import pygame
import time
from tkinter.filedialog import askopenfilename
from tkinter.messagebox import showerror, showwarning
import shutil
import os
import speech_recognition as sr
import threading

window = CTk()
window.geometry('1150x700')
pygame.mixer.init()

def volume_set(event):
    value = volume_slider_state_var.get()
    if event.delta == 120:
        volume_slider_state_var.set(value + 0.25)
        pygame.mixer_music.set_volume(value + 0.25)
    elif event.delta == -120:
        volume_slider_state_var.set(value - 0.25)
        pygame.mixer_music.set_volume(value - 0.25)

window.bind('<MouseWheel>', func=volume_set)

music_len = IntVar(value=0)
real_time = IntVar(value=0)

def get_current_time():
    current_time = real_time.get() + (int((pygame.mixer_music.get_pos()) / 1000))
    convert_current_time = time.strftime('%M:%S', time.gmtime(current_time))
    start_time_lbl.configure(text=convert_current_time)
    position_slider_state_var.set(value=current_time)
    index = playlist_listbox.curselection()
    if current_time + 1 == music_len.get():
        stop()
        if index + 1 < playlist_listbox.size():
            playlist_listbox.activate(index + 1)
            play()
        else:
            playlist_listbox.activate(0)
            play()
        real_time.set(value=0)
    start_time_lbl.after(1000, get_current_time)

def get_music_time_len():
    active_index = playlist_listbox.curselection()
    music_name = playlist_listbox.get(active_index)
    mp3 = music_tag.load_file(f'playlist/{music_name}')
    mp3_len = int(mp3["#Length"])
    music_len.set(value=mp3_len)
    position_slider.configure(to=mp3_len)
    convert_music_len = time.strftime('%M:%S', time.gmtime(mp3_len))
    end_time_lbl.configure(text=convert_music_len)

set_appearance_mode('dark')

window.grid_rowconfigure((0, 2), weight=0)
window.grid_rowconfigure(1, weight=2)
window.grid_columnconfigure(0, weight=1)

myfont = CTkFont(family='Lalezar', size=35, weight='bold')

music_name_lbl = CTkLabel(window, text='اسم آهنگ', font=myfont)
music_name_lbl.grid(row=0, column=0, pady=10)

music_detail_frame = CTkFrame(window, fg_color='transparent')
music_detail_frame.grid(column=0, row=1, sticky='nsew')
music_detail_frame.grid_columnconfigure((0, 1), weight=0)
music_detail_frame.grid_columnconfigure(1, weight=1)
music_detail_frame.grid_rowconfigure(1, weight=1)

album_image = CTkImage(Image.open('assets/album.jpg'), size=(480, 480))
image_lable = CTkLabel(music_detail_frame, text='', fg_color='transparent', image=album_image)
image_lable.grid(column=1, row=1, pady=35)

volume_frame = CTkFrame(music_detail_frame, fg_color='transparent')
volume_frame.grid(column=2, row=1, padx=25)

def set_volume(volume):
    pygame.mixer_music.set_volume(volume)

volume_slider_state_var = DoubleVar(value=1)
volume_slider = CTkSlider(volume_frame, orientation='vertical', height=100, width=25,
                          from_=0,
                          to=1,
                          variable=volume_slider_state_var,
                          command=set_volume
                          )
volume_slider.grid(column=0, row=1, pady=15)

controler_frame = CTkFrame(window, fg_color='transparent')
controler_frame.grid(column=0, row=2, sticky='nsew')

controler_frame.grid_columnconfigure(tuple((i for i in range(7))), weight=1)
controler_frame.grid_rowconfigure(0, weight=1)

play_image = CTkImage(Image.open('assets/play_light.png'), Image.open('assets/play_dark.png'), size=(48, 48))
pause_image = CTkImage(Image.open('assets/pause_light.png'), Image.open('assets/pause_dark.png'), size=(48, 48))
stop_image = CTkImage(Image.open('assets/stop_light.png'), Image.open('assets/stop_dark.png'), size=(48, 48))
next_image = CTkImage(Image.open('assets/right_light.png'), Image.open('assets/right_dark.png'), size=(48, 48))
previous_image = CTkImage(Image.open('assets/left_light.png'), Image.open('assets/left_dark.png'), size=(48, 48))

def play():
    if is_paused.get():
        pygame.mixer_music.unpause()
        is_paused.set(value=False)
    else:
        try:
            music_index = playlist_listbox.curselection()
            music_name = playlist_listbox.get(music_index)
            mp3 = music_tag.load_file(f'playlist/{music_name}')
            album_art_data = mp3['artwork'].first.data
            with open('assets/image.jpg', 'wb') as photo:
                photo.write(album_art_data)
            album_image.configure(light_image=Image.open('assets/image.jpg'), size=(300, 300))
            music_name_lbl.configure(text=music_name.replace('.mp3', ''))
            pygame.mixer_music.load(f'playlist/{music_name}')
            get_current_time()
            get_music_time_len()
            pygame.mixer_music.play()
        
        except:
            showerror('موزیک', 'لطفا درمنوی پلی لیست یک موزیک را انتخاب کنید')

def next():
    try:
        active_index = playlist_listbox.curselection()
        playlist_listbox.activate(active_index + 1)
        play()
    except IndexError:
        playlist_listbox.activate(0)
        play()

def previous():
    active_index = playlist_listbox.curselection()
    playlist_listbox.activate(active_index - 1)
    play()

def stop():
    active_index = playlist_listbox.curselection()
    playlist_listbox.deactivate(active_index)
    album_image.configure(light_image=Image.open('assets/album.jpg'))
    music_name_lbl.configure(text='اسم آهنگ', font=myfont)
    pygame.mixer_music.stop()

is_paused = BooleanVar(value=False)

def pause():
    if not is_paused.get():
        is_paused.set(value=True)
        pygame.mixer_music.pause()
    else:
        is_paused.set(value=False)
        pygame.mixer_music.unpause()

def slide(time):
    real_time.set(value=time)
    index = playlist_listbox.curselection()
    music_name = playlist_listbox.get(index)
    pygame.mixer_music.load(f'playlist/{music_name}')
    pygame.mixer_music.play(start=time)

play_btn = CTkButton(controler_frame, text='', fg_color='transparent', image=play_image, command=play)
pause_btn = CTkButton(controler_frame, text='', fg_color='transparent', image=pause_image, command=pause)
stop_btn = CTkButton(controler_frame, text='', fg_color='transparent', image=stop_image, command=stop)
next_btn = CTkButton(controler_frame, text='', fg_color='transparent', image=next_image, command=next)
previous_btn = CTkButton(controler_frame, text='', fg_color='transparent', image=previous_image, command=previous)

previous_btn.grid(column=1, row=0)
stop_btn.grid(column=2, row=0)
play_btn.grid(column=3, row=0)
pause_btn.grid(column=4, row=0)
next_btn.grid(column=5, row=0)

start_time_lbl = CTkLabel(controler_frame, text='00:00')
start_time_lbl.grid(column=0, row=1)

position_slider_state_var = IntVar(value=0)
position_slider = CTkSlider(controler_frame, height=20, fg_color=('#90EE90', '#9370DB'),
                            progress_color=('#228B22', '#8B008B'),
                            from_=0, to=100, variable=position_slider_state_var, command=slide)
position_slider.grid(column=1, row=1, columnspan=5, sticky='nsew', padx=20, pady=25)
end_time_lbl = CTkLabel(controler_frame, text='06:00')
end_time_lbl.grid(column=7, row=1)

sidebar_frame = CTkFrame(window, corner_radius=25)
sidebar_frame.grid(column=1, row=0, rowspan=4, sticky='nsew', pady=20, padx=15)

sidebar_frame.grid_rowconfigure(2, weight=1)

playlist_lbl = CTkLabel(sidebar_frame, text='لیست', font=myfont)
playlist_lbl.grid(row=0, column=0, pady=25, padx=10)

playlist_listbox = CTkListbox(sidebar_frame, height=360, width=250,
                              border_width=10,
                              button_color=('#228B22', '#8B008B'),
                              corner_radius=25,
                              font=CTkFont(size=15, weight='bold')
                              )

playlist_listbox.grid(row=1, column=0, padx=10)

def show():
    playlist_listbox.delete(0,END)
    musics=os.listdir('playlist')
    for music in musics:
        playlist_listbox.insert('end',music)

show()

btns_frame = CTkFrame(sidebar_frame, fg_color='transparent')
btns_frame.grid(row=3, column=0)

add_playlist_image = CTkImage(light_image=Image.open('assets/add_light.png'),
                              dark_image=Image.open('assets/add_dark.png'), size=(50, 50))
remove_playlist_image = CTkImage(light_image=Image.open('assets/remove_light.png'),
                                 dark_image=Image.open('assets/remove_dark.png'), size=(50, 50))

def add_music():
    try:
        musicpath = askopenfilename(title='choose music', filetypes=(('Mp3 Songs', '*.mp3'),))
        shutil.copy(musicpath, 'playlist')
        show()
    except:
        showerror('فایل', 'فایلی انتخاب نکردید')

def remove_music():
    try:
        index = playlist_listbox.curselection()
        musicname = playlist_listbox.get(index)
        os.remove(f'playlist/{musicname}')
        show()
    except:
        showwarning('حذف', 'برای حذف کردن اول در منوی پلی لیست آهنگی را انتخاب کنید')

add_play_list_btn = CTkButton(btns_frame, text='', fg_color='transparent', image=add_playlist_image, command=add_music)
remove_playlist_btn = CTkButton(btns_frame, text='', fg_color='transparent', image=remove_playlist_image,command=remove_music)

add_play_list_btn.grid(column=0, row=0)
remove_playlist_btn.grid(column=1, row=0)

# دستیار صوتی
def voice_assistant():
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
    
    while True:
        try:
            with microphone as source:
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source, timeout=3)
            
            text = recognizer.recognize_google(audio, language='en-US').lower()
            text = recognizer.recognize_google(audio, language='fa-IR').lower()
            print(f"تشخیص داده شد: {text}")
            
            if 'پخش' in text or 'پلی' in text or 'play' in text :
                window.after(0, play)
            elif 'قطع' in text or 'استاپ' in text or 'stop' in text:
                window.after(0, stop)
            elif 'مکس' in text or 'پاوز' in text or 'pause' in text:
                window.after(0, pause)
            elif 'بعدی' in text or 'نکست' in text or 'next' in text:
                window.after(0, next)
            elif 'قبلی' in text or 'پریویس' or 'previous' in text:
                window.after(0, previous)
                
        except sr.UnknownValueError:
            print("دستور صوتی تشخیص داده نشد")
        except sr.RequestError:
            print("خطا در اتصال به سرویس تشخیص صدا")
        except Exception as e:
            print(f"خطا: {e}")

# اجرای دستیار صوتی در یک ریسمان جداگانه
assistant_thread = threading.Thread(target=voice_assistant, daemon=True)
assistant_thread.start()

window.mainloop()