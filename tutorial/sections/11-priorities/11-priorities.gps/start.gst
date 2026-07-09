<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<gxl xmlns="http://www.gupro.de/GXL/gxl-1.0.dtd">
  <graph edgemode="directed" edgeids="false" role="graph" id="start">
    <node id="n0">
      <attr name="layout">
        <string>80 80 80 40</string>
      </attr>
    </node>
    <edge to="n0" from="n0">
      <attr name="label">
        <string>type:Robot</string>
      </attr>
    </edge>
    <edge to="n0" from="n0">
      <attr name="label">
        <string>flag:free</string>
      </attr>
    </edge>
    <node id="n1">
      <attr name="layout">
        <string>240 80 80 40</string>
      </attr>
    </node>
    <edge to="n1" from="n1">
      <attr name="label">
        <string>type:Location</string>
      </attr>
    </edge>
    <edge to="n1" from="n1">
      <attr name="label">
        <string>flag:depot</string>
      </attr>
    </edge>
    <node id="n2">
      <attr name="layout">
        <string>400 80 80 40</string>
      </attr>
    </node>
    <edge to="n2" from="n2">
      <attr name="label">
        <string>type:Location</string>
      </attr>
    </edge>
    <edge to="n2" from="n2">
      <attr name="label">
        <string>flag:shelf</string>
      </attr>
    </edge>
    <node id="n3">
      <attr name="layout">
        <string>560 80 80 40</string>
      </attr>
    </node>
    <edge to="n3" from="n3">
      <attr name="label">
        <string>type:Package</string>
      </attr>
    </edge>
    <edge to="n3" from="n3">
      <attr name="label">
        <string>flag:waiting</string>
      </attr>
    </edge>
    <node id="n4">
      <attr name="layout">
        <string>80 200 80 40</string>
      </attr>
    </node>
    <edge to="n4" from="n4">
      <attr name="label">
        <string>type:Location</string>
      </attr>
    </edge>
    <edge to="n4" from="n4">
      <attr name="label">
        <string>flag:charger</string>
      </attr>
    </edge>
    <node id="n5">
      <attr name="layout">
        <string>240 200 80 40</string>
      </attr>
    </node>
    <edge to="n5" from="n5">
      <attr name="label">
        <string>type:Robot</string>
      </attr>
    </edge>
    <edge to="n5" from="n5">
      <attr name="label">
        <string>flag:lowBattery</string>
      </attr>
    </edge>
    <edge to="n1" from="n0">
      <attr name="label">
        <string>at</string>
      </attr>
    </edge>
    <edge to="n2" from="n3">
      <attr name="label">
        <string>at</string>
      </attr>
    </edge>
    <edge to="n2" from="n1">
      <attr name="label">
        <string>route</string>
      </attr>
    </edge>
    <edge to="n1" from="n2">
      <attr name="label">
        <string>route</string>
      </attr>
    </edge>
    <edge to="n1" from="n4">
      <attr name="label">
        <string>route</string>
      </attr>
    </edge>
    <edge to="n4" from="n1">
      <attr name="label">
        <string>route</string>
      </attr>
    </edge>
    <edge to="n4" from="n5">
      <attr name="label">
        <string>at</string>
      </attr>
    </edge>
  </graph>
</gxl>
