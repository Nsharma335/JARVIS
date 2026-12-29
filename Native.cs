using System;
using System.Runtime.InteropServices;
[ComImport,Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class Enumerator{}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface Devices{
 void Skip();void GetDefault(int flow,int role,out Device d);}
[Guid("D666063F-1587-4E43-81F1-B948E807363F"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface Device{
 void Activate(ref Guid id,int ctx,IntPtr p,[MarshalAs(UnmanagedType.IUnknown)] out object o);}
[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface Volume{
 void A();void B();void C();void D();void Set(float value,ref Guid id);void E();void Get(out float value);}
namespace Bridge { public class Native{
 public static int Level(int n){Device d;((Devices)new Enumerator()).GetDefault(0,1,out d);object o;Guid id=typeof(Volume).GUID,g=Guid.Empty;d.Activate(ref id,23,IntPtr.Zero,out o);Volume v=(Volume)o;if(n>=0)v.Set(n/100f,ref g);float f;v.Get(out f);return (int)Math.Round(f*100);}
 [StructLayout(LayoutKind.Sequential,CharSet=CharSet.Unicode)] struct Cred{
 public uint flags,type;public string target,comment;public long time;public int size;public IntPtr blob;public uint persist,count;public IntPtr attrs;public string alias,user;}
 [DllImport("advapi32.dll",CharSet=CharSet.Unicode)]static extern bool CredRead(string t,int type,int flags,out IntPtr p);
 [DllImport("advapi32.dll",CharSet=CharSet.Unicode)]static extern bool CredWrite(ref Cred c,int flags);
 [DllImport("advapi32.dll")]static extern void CredFree(IntPtr p);
 [DllImport("advapi32.dll",CharSet=CharSet.Unicode)]public static extern bool CredDelete(string t,int type,int flags);
 public static string Read(string t){IntPtr p;if(!CredRead(t,1,0,out p))return "";try{var c=(Cred)Marshal.PtrToStructure(p,typeof(Cred));return Marshal.PtrToStringUni(c.blob,c.size/2);}finally{CredFree(p);}}
 public static bool Save(string t,string s){var c=new Cred{type=1,target=t,user="Desktop",persist=2,size=s.Length*2,blob=Marshal.StringToCoTaskMemUni(s)};try{return CredWrite(ref c,0);}finally{Marshal.ZeroFreeCoTaskMemUnicode(c.blob);}}
}
}
