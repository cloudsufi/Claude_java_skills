# Verified secure Java snippets

Used by the `code-review` command. Offer these fixes as written. Both were verified on Java 21 with the JDK only.

## Hardened XML parsing

With the JDK's default `DocumentBuilderFactory`, an XXE payload read a local file. The hardened builder below refused it ("DOCTYPE is disallowed"), the hardened StAX factory refused the entity, and both still parsed ordinary XML. They use `newDefaultInstance()` and `newDefaultFactory()` so they always get the JDK's own parser: with Xerces on the classpath, `newInstance()` returns Xerces, whose `setAttribute(ACCESS_EXTERNAL_DTD, ...)` throws `IllegalArgumentException`.

```java
import javax.xml.XMLConstants;
import javax.xml.parsers.DocumentBuilder;
import javax.xml.parsers.DocumentBuilderFactory;
import javax.xml.parsers.ParserConfigurationException;
import javax.xml.stream.XMLInputFactory;

static DocumentBuilder hardenedDocumentBuilder() throws ParserConfigurationException {
  DocumentBuilderFactory factory = DocumentBuilderFactory.newDefaultInstance();
  factory.setFeature(XMLConstants.FEATURE_SECURE_PROCESSING, true);
  factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
  factory.setFeature("http://xml.org/sax/features/external-general-entities", false);
  factory.setFeature("http://xml.org/sax/features/external-parameter-entities", false);
  factory.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false);
  factory.setXIncludeAware(false);
  factory.setExpandEntityReferences(false);
  factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "");
  factory.setAttribute(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "");
  return factory.newDocumentBuilder();
}

static XMLInputFactory hardenedXmlInputFactory() {
  XMLInputFactory factory = XMLInputFactory.newDefaultFactory();
  factory.setProperty(XMLInputFactory.SUPPORT_DTD, false);
  factory.setProperty(XMLInputFactory.IS_SUPPORTING_EXTERNAL_ENTITIES, false);
  return factory;
}
```

## AES-GCM sealing

Checked to round-trip, to detect a flipped bit (`AEADBadTagException`), and to give different ciphertext for the same plaintext.

```java
import java.nio.ByteBuffer;
import java.security.GeneralSecurityException;
import java.security.SecureRandom;
import javax.crypto.Cipher;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

private static final int IV_BYTES = 12;
private static final int TAG_BITS = 128;
private static final SecureRandom RANDOM = new SecureRandom();

/** Returns IV + ciphertext + tag. A fresh random IV every call: never reuse one under the same key. */
static byte[] seal(final SecretKey key, final byte[] plaintext, final byte[] aad)
    throws GeneralSecurityException {
  byte[] iv = new byte[IV_BYTES];
  RANDOM.nextBytes(iv);
  Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
  cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(TAG_BITS, iv));
  cipher.updateAAD(aad);
  byte[] sealed = cipher.doFinal(plaintext);
  return ByteBuffer.allocate(IV_BYTES + sealed.length).put(iv).put(sealed).array();
}

/** Throws AEADBadTagException if the message or its AAD was altered. */
static byte[] open(final SecretKey key, final byte[] message, final byte[] aad)
    throws GeneralSecurityException {
  Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
  cipher.init(Cipher.DECRYPT_MODE, key, new GCMParameterSpec(TAG_BITS, message, 0, IV_BYTES));
  cipher.updateAAD(aad);
  return cipher.doFinal(message, IV_BYTES, message.length - IV_BYTES);
}
```
