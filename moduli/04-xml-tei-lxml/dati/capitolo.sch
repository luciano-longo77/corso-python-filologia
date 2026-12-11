<?xml version="1.0" encoding="UTF-8"?>
<!-- Schematron di prova: regole che uno schema RelaxNG non sa esprimere. -->
<schema xmlns="http://purl.oclc.org/dsdl/schematron">
  <ns prefix="tei" uri="http://www.tei-c.org/ns/1.0"/>
  <pattern>
    <rule context="tei:seg">
      <assert test="contains(@ana, '#impact-')">Il seg <value-of select="@xml:id"/> non ha una classe d'impatto in @ana.</assert>
    </rule>
    <rule context="tei:subst">
      <assert test="count(tei:del) = 1 and count(tei:add) = 1">Un subst deve contenere un solo del e un solo add.</assert>
    </rule>
  </pattern>
</schema>
