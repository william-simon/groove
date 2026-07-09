// GROOVE: GRaphs for Object Oriented VErification
// Copyright 2003--2023 University of Twente

// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
// http://www.apache.org/licenses/LICENSE-2.0

// Unless required by applicable law or agreed to in writing,
// software distributed under the License is distributed on an
// "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
// either express or implied. See the License for the specific
// language governing permissions and limitations under the License.
/*
 * $Id$
 */
package nl.utwente.groove;

import java.io.IOException;

import javax.swing.SwingUtilities;

import nl.utwente.groove.gui.dialog.BugReportDialog;
import nl.utwente.groove.io.store.SystemStore;

/** Browser-oriented Simulator wrapper for loading hosted zipped grammars. */
public class CheerpSimulator {
    /** Publishes this wrapper to the surrounding CheerpJ JavaScript host. */
    public static native void nativeSetApplication(CheerpSimulator application);

    private nl.utwente.groove.gui.Simulator simulator;

    /**
     * Main method.
     * @param args optional grammar URL or path
     */
    static public void main(String[] args) {
        Thread.setDefaultUncaughtExceptionHandler(new Thread.UncaughtExceptionHandler() {
            @Override
            public void uncaughtException(Thread t, Throwable e) {
                new BugReportDialog(e);
                System.exit(1);
            }
        });

        try {
            if (args.length > 1) {
                throw new IOException("Usage: CheerpSimulator [<production-system-url>]");
            }
            var application = new CheerpSimulator();
            application.start(args.length == 1 ? args[0] : null);
            application.publishToJavaScript();
        } catch (IOException exc) {
            exc.printStackTrace();
            System.out.println(exc.getMessage());
        }
    }

    /** Opens a grammar in the already-running Simulator. */
    public String loadGrammar(String location) {
        if (location == null || location.trim().isEmpty()) {
            throw new IllegalArgumentException("Grammar location must not be empty");
        }
        if (this.simulator == null) {
            throw new IllegalStateException("Simulator not started");
        }
        SwingUtilities.invokeLater(new Runnable() {
            @Override
            public void run() {
                loadGrammarOnEventThread(location);
            }
        });
        return location;
    }

    private void start(String initialGrammar) {
        this.simulator = new nl.utwente.groove.gui.Simulator();
        this.simulator.start();
        if (initialGrammar != null) {
            loadGrammar(initialGrammar);
        }
    }

    private void publishToJavaScript() {
        new Thread(new Runnable() {
            @Override
            public void run() {
                nativeSetApplication(CheerpSimulator.this);
            }
        }, "CheerpJ JavaScript bridge").start();
    }

    private void loadGrammarOnEventThread(String location) {
        try {
            var store = SystemStore.newStore(location);
            this.simulator.getActions().getLoadGrammarAction().load(store);
        } catch (Exception exc) {
            new BugReportDialog(exc);
        }
    }
}
