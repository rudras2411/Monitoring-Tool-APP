import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;
import 'package:url_launcher/url_launcher.dart';

void main() => runApp(PingApp());
class PingApp extends StatelessWidget {
  @override Widget build(BuildContext context) {
    return MaterialApp(debugShowCheckedModeBanner: false, theme: ThemeData.dark(), home: Dashboard());
  }
}
class Device {
  String group, name, ip; String status="WAITING";
  int sent=0, success=0, failed=0;
  Device(this.group,this.name,this.ip);
  Map<String,dynamic> toJson()=>{"group":group,"name":name,"ip":ip};
  factory Device.fromJson(Map<String,dynamic> j)=>Device(j["group"],j["name"],j["ip"]);
}
class WebsiteItem { String name,url,status="WAITING",code="--"; WebsiteItem(this.name,this.url); }

class Dashboard extends StatefulWidget { @override _DashboardState createState()=>_DashboardState(); }
class _DashboardState extends State<Dashboard> {
  List<String> groups=["SEOYON","ELIAS","SHAKHTI","CCTV NVRs","CUSTOM","WEBSITES"];
  String selectedGroup="SEOYON"; bool paused=false; String search="";
  List<Device> devices=[
    Device("SEOYON","Core Switch","172.22.100.254"),
    Device("SEOYON","Database-1","172.22.151.201"),
    Device("SEOYON","Database-2","172.22.151.202"),
    Device("SEOYON","VS-1","172.22.151.162"),
    Device("SEOYON","VS-2","172.22.151.163"),
    Device("SEOYON","NetApp-1","172.22.151.170"),
    Device("SEOYON","NetApp-2","172.22.151.171"),
    Device("SEOYON","SAN 1","172.22.151.180"),
    Device("SEOYON","SAN 2","172.22.151.181"),
    Device("SEOYON","Jio WAN","115.247.221.1"),
    Device("SEOYON","BSNL WAN","117.252.82.43"),
    Device("SEOYON","SIS","172.22.151.152"),
    Device("SEOYON","AD Server","172.22.151.161"),
    Device("SEOYON","Veritas","172.22.151.140"),
    Device("SEOYON","ALC-1","172.22.151.159"),
    Device("SEOYON","ALC-2","172.22.151.158"),
    Device("SEOYON","NAS-Storage","172.22.151.100"),
    Device("SEOYON","Firewall","172.22.150.1"),
    Device("ELIAS","Elias Firewall","172.22.100.2"),
    Device("ELIAS","Elias JIO","115.245.47.98"),
    Device("ELIAS","Elias BSNL","117.206.87.98"),
    Device("ELIAS","Elias MES PC-1","172.22.98.15"),
    Device("SHAKHTI","Shakthi Firewall","172.22.94.1"),
    Device("SHAKHTI","Shakthi Core Switch","172.22.94.254"),
    Device("SHAKHTI","Shakthi JIO","115.241.210.66"),
    Device("SHAKHTI","Shakthi BSNL","61.1.165.190"),
    Device("SHAKHTI","Shakthi VLAN 94(Infra)","172.22.94.254"),
    Device("SHAKHTI","Shakthi VLAN 95(Plant PC)","172.22.95.254"),
    Device("SHAKHTI","Shakthi VLAN 96(MES)","172.22.96.254"),
    Device("SHAKHTI","Shakthi VLAN 97(CCTV)","172.22.97.254"),
    Device("SHAKHTI","Shakthi MES PC-1","172.22.96.206"),
    Device("SHAKHTI","Shakthi MES PC-2","172.22.96.221"),
    Device("SHAKHTI","Shakthi Desktop-1","172.22.95.105"),
    Device("SHAKHTI","Shakthi Desktop-2","172.22.95.106"),
    Device("CCTV NVRs","CCTV NVR 1","172.22.158.11"),
    Device("CCTV NVRs","CCTV NVR 2","172.22.158.12"),
    Device("CCTV NVRs","CCTV NVR 3","172.22.158.13"),
    Device("CCTV NVRs","CCTV NVR 4","172.22.158.14"),
    Device("CCTV NVRs","CCTV NVR 5","172.22.158.17"),
    Device("CCTV NVRs","CCTV NVR 6","172.22.158.19"),
    Device("CCTV NVRs","CCTV NVR 7","172.22.158.16"),
    Device("CCTV NVRs","CCTV NVR 8","172.22.158.20"),
    Device("CCTV NVRs","CCTV NVR 9","172.22.158.8"),
    Device("CCTV NVRs","CCTV NVR 10","172.22.158.9"),
  ];
  List<WebsiteItem> websites=[
    WebsiteItem("Speed Test","https://fast.com"),
    WebsiteItem("Google","https://www.google.com"),
    WebsiteItem("CKD Portal","https://ckd.gia.net.in/webapp/index.html"),
    WebsiteItem("KMI Portal","https://kvn.kiaindia.net/irj/portal"),
    WebsiteItem("Invoice","https://einvoice1.gst.gov.in/"),
    WebsiteItem("SCM Portal","http://scm.seoyonehap.com/Home/EPBase/EPLogin.aspx?v=20190329080000"),
  ];

  @override void initState(){ super.initState(); loadDevices();
    Timer.periodic(Duration(seconds:1),(_){ if(!paused) pingAll(); });
    Timer.periodic(Duration(seconds:10),(_){ if(!paused) checkWebsites(); });
  }
  Future<void> loadDevices() async {
    final p=await SharedPreferences.getInstance();
    final s=p.getString("custom_devices"); final g=p.getStringList("custom_groups");
    if(g!=null) setState(()=>groups=g);
    if(s!=null){ final list=jsonDecode(s) as List; setState(()=>devices.addAll(list.map((e)=>Device.fromJson(e)).where((d)=>!devices.any((x)=>x.ip==d.ip && x.name==d.name)))); }
  }
  Future<void> saveDevices() async {
    final p=await SharedPreferences.getInstance();
    await p.setString("custom_devices", jsonEncode(devices.map((e)=>e.toJson()).toList()));
    await p.setStringList("custom_groups", groups);
  }
  Future<void> pingAll() async {
    for(var d in devices){
      try{ var r=await Process.run('ping',['-c','1','-W','1',d.ip]); bool ok=r.stdout.toString().contains("bytes from");
        setState((){ d.sent++; if(ok){d.success++; d.status="UP";} else {d.failed++; d.status="DOWN";} });
      }catch(e){ setState(()=>d.status="DOWN"); }
    }
  }
  Future<void> checkWebsites() async {
    for(var w in websites){
      try{ var r=await http.get(Uri.parse(w.url)).timeout(Duration(seconds:8)); setState(()=>{w.status=r.statusCode<400?"UP":"DOWN", w.code="${r.statusCode}"}); }
      catch(e){ setState(()=>{w.status="DOWN", w.code="ERR"}); }
    }
  }
  List<Device> get filtered=>devices.where((d)=>d.group==selectedGroup && (search.isEmpty || d.name.toLowerCase().contains(search.toLowerCase()) || d.ip.contains(search))).toList();

  void showAddDeviceDialog(){
    String name="",ip="",newGroupName=""; String sel=selectedGroup=="WEBSITES"?"SEOYON":selectedGroup;
    showDialog(context:context, builder:(ctx)=>StatefulBuilder(builder:(ctx,setD)=>AlertDialog(
      title:Text("Add Device - Any Group"),
      content:Column(mainAxisSize:MainAxisSize.min, children:[
        TextField(decoration:InputDecoration(labelText:"Device Name"), onChanged:(v)=>name=v),
        TextField(decoration:InputDecoration(labelText:"IP Address Ex: 172.22.96.230"), keyboardType:TextInputType.number, onChanged:(v)=>ip=v),
        SizedBox(height:12),
        DropdownButton<String>(isExpanded:true, value:groups.contains(sel)?sel:groups.first, items:groups.where((g)=>g!="WEBSITES").map((g)=>DropdownMenuItem(value:g, child:Text(g))).toList(), onChanged:(v)=>setD(()=>sel=v!)),
        TextButton(onPressed:(){ showDialog(context:context, builder:(_)=>AlertDialog(title:Text("New Group Name"), content:TextField(onChanged:(v)=>newGroupName=v, decoration:InputDecoration(hintText:"Ex: PRESS SHOP")), actions:[ElevatedButton(onPressed:(){ if(newGroupName.isNotEmpty){ setD(()=>{groups.add(newGroupName); sel=newGroupName;}); Navigator.pop(context); } }, child:Text("CREATE"))])); }, child:Text("+ Create New Group")),
      ]),
      actions:[TextButton(onPressed:()=>Navigator.pop(context), child:Text("Cancel")), ElevatedButton(onPressed:(){ if(name.isNotEmpty&&ip.isNotEmpty){ setState(()=>{devices.add(Device(sel,name,ip)), selectedGroup=sel}); saveDevices(); Navigator.pop(context); } }, child:Text("SAVE"))],
    )));
  }
  void showEditDelete(Device d){
    showDialog(context:context, builder:(_)=>AlertDialog(title:Text(d.name), content:Text("IP: ${d.ip}\nGroup: ${d.group}\nStatus: ${d.status}"), actions:[
      TextButton(onPressed:(){ setState(()=>devices.remove(d)); saveDevices(); Navigator.pop(context); }, child:Text("DELETE", style:TextStyle(color:Colors.red))),
      TextButton(onPressed:()=>Navigator.pop(context), child:Text("CLOSE")),
      ElevatedButton(onPressed:(){ Navigator.pop(context); Navigator.push(context, MaterialPageRoute(builder:(_)=>CmdScreen(device:d))); }, child:Text("OPEN CMD")),
    ]));
  }
  @override Widget build(BuildContext context){
    return Scaffold(backgroundColor:Color(0xFF0E1921),
      appBar:AppBar(title:Text("NETWORK PINGING MONITOR"), backgroundColor:Color(0xFF0E1921), actions:[IconButton(icon:Icon(paused?Icons.play_arrow:Icons.pause), onPressed:()=>setState(()=>paused=!paused))]),
      floatingActionButton:selectedGroup!="WEBSITES"?FloatingActionButton(onPressed:showAddDeviceDialog, child:Icon(Icons.add), backgroundColor:Colors.green):null,
      body:Column(children:[
        SingleChildScrollView(scrollDirection:Axis.horizontal, child:Row(children:groups.map((g)=>Padding(padding:EdgeInsets.all(4), child:ChoiceChip(label:Text(g), selected:selectedGroup==g, onSelected:(_)=>setState(()=>selectedGroup=g)))).toList())),
        Padding(padding:EdgeInsets.all(8), child:TextField(decoration:InputDecoration(hintText:"Search Name / IP", prefixIcon:Icon(Icons.search), border:OutlineInputBorder()), onChanged:(v)=>setState(()=>search=v))),
        Expanded(child:selectedGroup=="WEBSITES"?GridView.builder(gridDelegate:SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount:2), itemCount:websites.length, itemBuilder:(c,i){ var w=websites[i]; return GestureDetector(onTap:()=>launchUrl(Uri.parse(w.url), mode:LaunchMode.externalApplication), child:Card(color:w.status=="UP"?Colors.green[800]:w.status=="DOWN"?Colors.red[800]:Colors.grey[800], child:Center(child:Column(mainAxisAlignment:MainAxisAlignment.center, children:[Text(w.name, textAlign:TextAlign.center, style:TextStyle(fontWeight:FontWeight.bold)), Text(w.url, textAlign:TextAlign.center, style:TextStyle(fontSize:10)), Text(w.status, style:TextStyle(fontSize:20)), Text("HTTP: ${w.code}")])))); })
        :GridView.builder(gridDelegate:SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount:2), itemCount:filtered.length, itemBuilder:(c,i){ var d=filtered[i]; return GestureDetector(onTap:()=>Navigator.push(context, MaterialPageRoute(builder:(_)=>CmdScreen(device:d))), onLongPress:()=>showEditDelete(d), child:Card(color:d.status=="UP"?Colors.green[800]:d.status=="DOWN"?Colors.red[800]:Colors.grey[800], child:Center(child:Column(mainAxisAlignment:MainAxisAlignment.center, children:[Text(d.name, textAlign:TextAlign.center, style:TextStyle(fontWeight:FontWeight.bold)), Text(d.ip), Text(d.status, style:TextStyle(fontSize:22, fontWeight:FontWeight.bold)), Text("Sent:${d.sent} Fail:${d.failed}"), Text("Tap for CMD • Long Press Delete")])))); })),
      ]),
    );
  }
}

class CmdScreen extends StatefulWidget { final Device device; CmdScreen({required this.device}); @override _CmdScreenState createState()=>_CmdScreenState(); }
class _CmdScreenState extends State<CmdScreen> {
  String logs=""; TextEditingController ctrl=TextEditingController(); bool running=true;
  @override void initState(){ super.initState(); logs="C:\\> ping ${widget.device.ip} -t\n"; startLoop(); }
  void startLoop() async { while(running){ var r=await Process.run('ping',['-c','1','-W','1',widget.device.ip]); if(!mounted) return; setState(()=>logs+=r.stdout.toString().contains("bytes from")?"Reply from ${widget.device.ip}: bytes=32 time=2ms TTL=64\n":"Request timed out.\n"); await Future.delayed(Duration(seconds:1)); } }
  void runCustom(String cmd) async { if(cmd.trim().isEmpty) return; setState(()=>logs+="\nC:\\> $cmd\n"); var parts=cmd.trim().split(" "); String target=parts.length>1?parts.last:widget.device.ip; var r=await Process.run('ping',['-c','1','-W','1',target]); setState(()=>logs+=r.stdout.toString().contains("bytes from")?"Reply from $target: bytes=32 time=2ms TTL=64\n":"Request timed out.\n"); ctrl.clear(); }
  @override void dispose(){ running=false; super.dispose(); }
  @override Widget build(BuildContext context){ return Scaffold(backgroundColor:Colors.black, appBar:AppBar(title:Text("CMD - ${widget.device.name}"), backgroundColor:Colors.black), body:Column(children:[Expanded(child:SingleChildScrollView(reverse:true, child:Padding(padding:EdgeInsets.all(8), child:Text(logs, style:TextStyle(color:Colors.greenAccent, fontFamily:'monospace'))))), Padding(padding:EdgeInsets.all(8), child:Row(children:[Expanded(child:TextField(controller:ctrl, style:TextStyle(color:Colors.white), decoration:InputDecoration(hintText:"Type: ping 172.22.151.201", hintStyle:TextStyle(color:Colors.grey), prefixText:"C:\\> ", prefixStyle:TextStyle(color:Colors.greenAccent)), onSubmitted:runCustom)), IconButton(icon:Icon(Icons.send, color:Colors.greenAccent), onPressed:()=>runCustom(ctrl.text))]))])); }
}